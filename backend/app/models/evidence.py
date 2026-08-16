import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import text, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()")
    )
    loss_report_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loss_reports.id", ondelete="CASCADE"), nullable=False
    )
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(20), default="photo", nullable=False)
    # Extracted EXIF / device GPS — stored as plain numerics for direct comparison
    latitude: Mapped[float | None] = mapped_column(Numeric(10, 8), nullable=True)
    longitude: Mapped[float | None] = mapped_column(Numeric(11, 8), nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    quality_score: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    # 64-char hex string of the pHash (for exact-match lookups)
    perceptual_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # 64-dimensional binary vector (each bit of pHash → float32 0/1) for pgvector ANN search
    hash_embedding: Mapped[list[float] | None] = mapped_column(Vector(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    loss_report: Mapped["LossReport"] = relationship(back_populates="evidence")  # type: ignore[name-defined]

    __table_args__ = (
        Index("idx_evidence_phash", "perceptual_hash"),
    )