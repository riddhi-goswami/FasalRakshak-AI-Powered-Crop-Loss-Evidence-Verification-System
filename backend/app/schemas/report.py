import uuid
from datetime import datetime

from pydantic import BaseModel


class LocationOut(BaseModel):
    lat: float
    lng: float


class AnomalyFlagOut(BaseModel):
    flag_type: str
    severity: str
    reason: str
    score: float | None = None


class AIAssessmentOut(BaseModel):
    crop_detected: str
    damage_type: str
    damage_percentage: float
    quality_score: float
    blur_score: float
    weather_correlation: float
    anomaly_flags: list[AnomalyFlagOut] = []


class LossReportOut(BaseModel):
    id: uuid.UUID
    farmer_name: str
    farmer_phone: str
    village: str
    district: str
    state: str
    crop_type: str
    incident_type: str
    incident_time: datetime
    status: str
    priority: str
    confidence_score: float
    location: LocationOut
    evidence_image_url: str | None = None
    ai_assessment: AIAssessmentOut | None = None

    model_config = {"from_attributes": True}


class ReportSubmitResponse(BaseModel):
    id: uuid.UUID
    confidence_score: float
    status: str
    priority: str


class StatusUpdateRequest(BaseModel):
    status: str
    remarks: str | None = None
