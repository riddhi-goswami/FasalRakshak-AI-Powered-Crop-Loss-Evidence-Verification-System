import uuid
from datetime import datetime

from sqlalchemy import text, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()")
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        String(20), nullable=False  # 'farmer' | 'official' | 'admin'
    )
    language: Mapped[str] = mapped_column(String(10), default="hi", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    farms: Mapped[list["Farm"]] = relationship(back_populates="farmer")  # type: ignore[name-defined]
    loss_reports: Mapped[list["LossReport"]] = relationship(back_populates="farmer")  # type: ignore[name-defined]