import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, String, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()")
    )
    farm_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False
    )
    crop_type: Mapped[str] = mapped_column(String(50), nullable=False)
    variety: Mapped[str | None] = mapped_column(String(50), nullable=True)
    sowing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    season: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Relationships
    farm: Mapped["Farm"] = relationship(back_populates="crops")  # type: ignore[name-defined]
    loss_reports: Mapped[list["LossReport"]] = relationship(back_populates="crop")  # type: ignore[name-defined]
