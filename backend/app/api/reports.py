"""
Loss Report endpoints — exactly per API_SPECIFICATION.md + ERROR_HANDLING.md.

GET  /api/reports                     — Official inbox (official | admin)
POST /api/reports/submit              — Farmer submits a new loss report (farmer)
PATCH /api/reports/{report_id}/status — Official updates claim status (official | admin)
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, require_role
from app.config import settings
from app.db.session import get_db
from app.models.anomaly_flag import AnomalyFlag
from app.models.case_history import CaseHistory
from app.models.crop import Crop
from app.models.farm import Farm
from app.models.loss_report import LossReport
from app.models.user import User
from app.schemas.common import StandardResponse
from app.schemas.report import (
    AIAssessmentOut,
    AnomalyFlagOut,
    LocationOut,
    LossReportOut,
    ReportSubmitResponse,
)
from app.services.storage_service import generate_presigned_get_url, upload_bytes
from app.workers.consumer import publish_ai_event

router = APIRouter(prefix="/reports", tags=["Loss Reports"])

VALID_STATUSES = {"verified", "rejected", "more_info_required", "under_review"}


def _build_report_out(report: LossReport, farmer: User, farm: Farm, crop: Crop) -> LossReportOut:
    """
    Assembles the LossReportOut response shape defined in API_SPECIFICATION.md,
    including the embedded ai_assessment block if assessments exist.
    """
    from geoalchemy2.shape import to_shape
    point = to_shape(report.location)

    # Latest AI assessment
    ai_out = None
    if report.ai_assessments:
        latest_ai = report.ai_assessments[-1]
        latest_weather = report.weather_events[-1] if report.weather_events else None
        flags_out = [
            AnomalyFlagOut(
                flag_type=f.flag_type,
                severity=f.severity,
                reason=f.reason,
                score=float(f.score) if f.score is not None else None,
            )
            for f in report.anomaly_flags
        ]
        # Reconstruct blur_score from quality_score inverse (stored on evidence)
        blur_score = 0.0
        quality_score = 0.0
        if report.evidence:
            ev = report.evidence[0]
            quality_score = float(ev.quality_score or 0.0)
            # Reverse of normalise_blur_to_quality: blur = (quality/100)*300
            blur_score = (quality_score / 100.0) * 300.0

        ai_out = AIAssessmentOut(
            crop_detected=latest_ai.crop_prediction,
            damage_type=latest_ai.damage_type,
            damage_percentage=float(latest_ai.damage_percentage),
            quality_score=quality_score,
            blur_score=round(blur_score, 2),
            weather_correlation=float(latest_weather.anomaly_score) if latest_weather else 0.0,
            anomaly_flags=flags_out,
        )

    # Latest evidence image URL
    image_url = None
    if report.evidence:
        obj_name = report.evidence[0].file_url.split(f"{settings.minio_bucket_name}/")[-1]
        try:
            image_url = generate_presigned_get_url(obj_name)
        except Exception:
            image_url = report.evidence[0].file_url

    return LossReportOut(
        id=report.id,
        farmer_name=farmer.name,
        farmer_phone=farmer.phone,
        village=farm.village,
        district=farm.district,
        state=farm.state,
        crop_type=crop.crop_type,
        incident_type=report.incident_type,
        incident_time=report.incident_time,
        status=report.status,
        priority=report.priority,
        confidence_score=float(report.confidence_score),
        location=LocationOut(lat=point.y, lng=point.x),
        evidence_image_url=image_url,
        ai_assessment=ai_out,
    )


@router.get("", response_model=StandardResponse[list[LossReportOut]])
async def get_loss_reports(
    _current_user: User = Depends(require_role("official", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """GET /api/reports — Official inbox, ordered newest first."""
    result = await db.execute(
        select(LossReport)
        .options(
            selectinload(LossReport.farmer),
            selectinload(LossReport.farm),
            selectinload(LossReport.crop),
            selectinload(LossReport.evidence),
            selectinload(LossReport.ai_assessments),
            selectinload(LossReport.weather_events),
            selectinload(LossReport.anomaly_flags),
        )
        .order_by(LossReport.created_at.desc())
    )
    reports = result.scalars().all()

    data = [
        _build_report_out(r, r.farmer, r.farm, r.crop)
        for r in reports
    ]
    return StandardResponse(status="success", data=data)


@router.get("/me", response_model=StandardResponse[list[LossReportOut]])
async def get_my_reports(
    current_user: User = Depends(require_role("farmer")),
    db: AsyncSession = Depends(get_db),
):
    """GET /api/reports/me — Farmer inbox, ordered newest first."""
    result = await db.execute(
        select(LossReport)
        .where(LossReport.farmer_id == current_user.id)
        .options(
            selectinload(LossReport.farmer),
            selectinload(LossReport.farm),
            selectinload(LossReport.crop),
            selectinload(LossReport.evidence),
            selectinload(LossReport.ai_assessments),
            selectinload(LossReport.weather_events),
            selectinload(LossReport.anomaly_flags),
        )
        .order_by(LossReport.created_at.desc())
    )
    reports = result.scalars().all()

    data = [
        _build_report_out(r, r.farmer, r.farm, r.crop)
        for r in reports
    ]
    return StandardResponse(status="success", data=data)


@router.post("/submit", response_model=StandardResponse[ReportSubmitResponse], status_code=201)
async def submit_loss_report(
    crop_type: str = Form(...),
    incident_type: str = Form(...),
    village: str = Form(...),
    district: str = Form(...),
    state: str = Form(...),
    lat: float = Form(...),
    lng: float = Form(...),
    incident_time: str = Form(...),   # ISO-8601 string
    description: str = Form(""),
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("farmer")),
    db: AsyncSession = Depends(get_db),
):
    """POST /api/reports/submit — Farmer submits a new loss report with evidence image."""
    # ── Validate file type ───────────────────────────────────────────────────
    if file.content_type not in {"image/jpeg", "image/jpg", "image/png", "image/webp"}:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Evidence file must be JPEG, PNG, or WebP.",
        )

    # ── Resolve or create Farm for this farmer ───────────────────────────────
    farm_result = await db.execute(
        select(Farm).where(
            Farm.farmer_id == current_user.id,
            Farm.village == village,
            Farm.district == district,
        )
    )
    farm = farm_result.scalar_one_or_none()
    if farm is None:
        farm = Farm(
            farmer_id=current_user.id,
            farm_name=f"{village} Farm",
            area_acres=1.0,
            village=village,
            district=district,
            state=state,
            location=from_shape(Point(lng, lat), srid=4326),
        )
        db.add(farm)
        await db.flush()

    # ── Resolve or create Crop ───────────────────────────────────────────────
    crop_result = await db.execute(
        select(Crop).where(Crop.farm_id == farm.id, Crop.crop_type == crop_type)
    )
    crop = crop_result.scalar_one_or_none()
    if crop is None:
        crop = Crop(farm_id=farm.id, crop_type=crop_type)
        db.add(crop)
        await db.flush()

    # ── Parse incident_time ──────────────────────────────────────────────────
    try:
        parsed_time = datetime.fromisoformat(incident_time)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="incident_time must be a valid ISO-8601 datetime string.",
        )

    # ── Create LossReport record ─────────────────────────────────────────────
    loss_report = LossReport(
        farmer_id=current_user.id,
        farm_id=farm.id,
        crop_id=crop.id,
        incident_type=incident_type,
        incident_time=parsed_time,
        description=description,
        location=from_shape(Point(lng, lat), srid=4326),
        status="submitted",
        priority="medium",
        confidence_score=0.00,
    )
    db.add(loss_report)
    await db.flush()   # get loss_report.id before commit

    # ── Upload image to MinIO ────────────────────────────────────────────────
    image_bytes = await file.read()
    object_name = f"evidence/{loss_report.id}/{uuid.uuid4().hex}.jpg"
    upload_bytes(object_name, image_bytes, content_type=file.content_type or "image/jpeg")

    await db.commit()

    # ── Publish event to Redis Stream → triggers AI pipeline ─────────────────
    await publish_ai_event(
        redis_url=settings.redis_url,
        loss_report_id=str(loss_report.id),
        object_name=object_name,
        lat=lat,
        lon=lng,
    )

    return StandardResponse(
        status="success",
        message="Loss report submitted. AI verification is in progress.",
        data=ReportSubmitResponse(
            id=loss_report.id,
            confidence_score=0.00,
            status="submitted",
            priority="medium",
        ),
    )


@router.patch("/{report_id}/status", response_model=StandardResponse[dict])
async def update_report_status(
    report_id: uuid.UUID,
    new_status: str = Form(..., alias="status"),
    remarks: str | None = Form(None),
    current_user: User = Depends(require_role("official", "admin")),
    db: AsyncSession = Depends(get_db),
):
    """PATCH /api/reports/{report_id}/status — Official updates claim status with audit log."""
    if new_status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {VALID_STATUSES}",
        )

    report = await db.get(LossReport, report_id)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    old_status = report.status
    report.status = new_status

    # Append immutable audit record
    history = CaseHistory(
        loss_report_id=report.id,
        old_status=old_status,
        new_status=new_status,
        changed_by=current_user.id,
        remarks=remarks,
    )
    db.add(history)
    await db.commit()

    return StandardResponse(
        status="success",
        data={
            "id": str(report.id),
            "status": new_status,
            "remarks": remarks,
        },
    )
