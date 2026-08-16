import uuid
from datetime import datetime

from sqlalchemy import text, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class WeatherEvent(Base):
    __tablename__ = "weather_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()")
    )
    loss_report_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loss_reports.id", ondelete="CASCADE"), nullable=False
    )
    rainfall_mm: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    max_temperature: Mapped[float | None] = mapped_column(Numeric(4, 1), nullable=True)
    wind_speed_kmh: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    event_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    anomaly_score: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    source: Mapped[str] = mapped_column(String(50), default="Open-Meteo API", nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Relationships
    loss_report: Mapped["LossReport"] = relationship(back_populates="weather_events")  # type: ignore[name-defined]