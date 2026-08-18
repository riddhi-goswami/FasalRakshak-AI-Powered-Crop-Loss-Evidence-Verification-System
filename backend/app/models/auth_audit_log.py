import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class AuthAuditLog(Base):
    """
    Phase 5.5 — immutable audit trail for auth events (mirrors the
    case_history pattern used for loss report status changes).

    event_type: 'login_success' | 'login_failure' | 'logout' |
                'account_created' | 'role_change'
    """
    __tablename__ = "auth_audit_log"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()")
    )

    # Nullable — a failed login with a phone number that doesn't exist has no user to point to.
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Kept even when user_id resolves, so the log is self-contained and
    # readable without a join — and still useful when user_id is None.
    phone_attempted: Mapped[str | None] = mapped_column(String(20), nullable=True)

    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)  # IPv6-safe length
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
