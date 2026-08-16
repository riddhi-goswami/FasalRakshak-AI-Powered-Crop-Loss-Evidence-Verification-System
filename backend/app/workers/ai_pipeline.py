"""
AI Processing Pipeline Worker — orchestrates CV + Weather + Scoring per ARCHITECTURE.md.
Consumed by the Redis Stream consumer group.

Pipeline (per the sequence diagram in ARCHITECTURE.md):
  1. Fetch evidence image bytes from MinIO.
  2. Run CV analysis (blur, pHash, MobileNetV3).
  3. Duplicate check via pgvector.
  4. Persist Evidence record.
  5. Persist AIAssessment record.
  6. Fetch weather from Open-Meteo.
  7. Persist WeatherEvent record.
  8. Compute composite confidence score.
  9. Collect anomaly flags.
  10. Update LossReport.confidence_score, .priority.
"""
from __future__ import annotations

import uuid
from datetime import UTC, datetime

from minio import Minio
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.ai_assessment import AIAssessment
from app.models.anomaly_flag import AnomalyFlag
from app.models.evidence import Evidence
from app.models.loss_report import LossReport
from app.models.weather_event import WeatherEvent
from app.services import cv_service, scoring_service, weather_service


def _fetch_image_from_minio(object_name: str) -> bytes:
    client = Minio(
        endpoint=settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
    )
    response = client.get_object(settings.minio_bucket_name, object_name)
    data = response.read()
    response.close()
    response.release_conn()
    return data


async def run_ai_pipeline(
    db: AsyncSession,
    loss_report: LossReport,
    object_name: str,
    lat: float,
    lon: float,
) -> None:
    """
    Full async AI pipeline. Called by the Redis Stream consumer
    after a loss_report_created event is received.
    """
    # ── 1. Fetch image bytes from MinIO ─────────────────────────────────────
    image_bytes = _fetch_image_from_minio(object_name)

    # ── 2. CV analysis ───────────────────────────────────────────────────────
    cv_result = await cv_service.analyse_image(image_bytes)

    # ── 3. Duplicate check via pgvector ─────────────────────────────────────
    duplicate = await cv_service.find_duplicate(db, cv_result.hash_embedding)
    is_duplicate = duplicate is not None

    # ── 4. Persist Evidence record ───────────────────────────────────────────
    presigned_url = f"http://{settings.minio_endpoint}/{settings.minio_bucket_name}/{object_name}"
    evidence = Evidence(
        loss_report_id=loss_report.id,
        file_url=presigned_url,
        evidence_type="photo",
        latitude=lat,
        longitude=lon,
        captured_at=datetime.now(UTC),
        quality_score=cv_result.quality_score,
        perceptual_hash=cv_result.perceptual_hash,
        hash_embedding=cv_result.hash_embedding,
    )
    db.add(evidence)

    # ── 5. Persist AIAssessment record ───────────────────────────────────────
    ai_assessment = AIAssessment(
        loss_report_id=loss_report.id,
        crop_prediction=cv_result.predicted_class,
        damage_type=cv_result.damage_type,
        damage_percentage=cv_result.damage_percentage,
        confidence=round(cv_result.vision_confidence * 100.0, 2),
        model_version=settings.cv_model_version,
    )
    db.add(ai_assessment)

    # ── 6. Fetch weather data ────────────────────────────────────────────────
    incident_date = loss_report.incident_time.date()
    weather = await weather_service.fetch_weather_correlation(
        lat=lat,
        lon=lon,
        incident_date=incident_date,
        incident_type=loss_report.incident_type,
    )

    # ── 7. Persist WeatherEvent record ───────────────────────────────────────
    weather_event = WeatherEvent(
        loss_report_id=loss_report.id,
        rainfall_mm=weather.rainfall_mm,
        max_temperature=weather.max_temperature,
        wind_speed_kmh=weather.wind_speed_kmh,
        event_type=weather.event_type,
        anomaly_score=weather.anomaly_score,
        source=weather.source,
        timestamp=weather.timestamp,
    )
    db.add(weather_event)

    # ── 8. Composite confidence score ────────────────────────────────────────
    score = scoring_service.compute_confidence(
        quality_score=cv_result.quality_score,
        vision_confidence_0_to_1=cv_result.vision_confidence,
        weather_anomaly_score=weather.anomaly_score,
        has_duplicate_flag=is_duplicate,
    )

    # ── 9. Collect anomaly flags ─────────────────────────────────────────────
    flags: list[AnomalyFlag] = []

    if cv_result.blur_score < settings.blur_threshold:
        flags.append(AnomalyFlag(
            loss_report_id=loss_report.id,
            flag_type="blur_warning",
            severity="warning",
            reason=(
                f"Image Laplacian variance ({cv_result.blur_score:.1f}) is below the "
                f"blur threshold ({settings.blur_threshold}). Manual re-inspection recommended."
            ),
            score=cv_result.blur_score,
        ))

    if is_duplicate and duplicate is not None:
        flags.append(AnomalyFlag(
            loss_report_id=loss_report.id,
            flag_type="image_duplicate",
            severity="critical",
            reason=(
                f"Perceptual hash ({cv_result.perceptual_hash}) matches a previously submitted "
                f"evidence image (ID: {duplicate.id}). Possible fraudulent reuse."
            ),
            score=0.0,
        ))

    for flag in flags:
        db.add(flag)

    # ── 10. Update LossReport ────────────────────────────────────────────────
    has_critical = any(f.severity == "critical" for f in flags)
    loss_report.confidence_score = score.composite_score
    loss_report.priority = scoring_service.derive_priority(score.composite_score, has_critical)
    loss_report.status = "under_review"

    await db.commit()
