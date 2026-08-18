"""
Phase 5.5 — Auth audit logging.

Separate from auth_service.py (token/password logic) so logging concerns
stay isolated and this can be called from anywhere (auth.py, deps.py, etc.)
without circular imports.

Commits independently of the caller's transaction — a failed login doesn't
otherwise call db.commit() at all, so the log entry must persist itself
rather than riding along with some other operation that may not happen.
"""
from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth_audit_log import AuthAuditLog


async def log_auth_event(
    db: AsyncSession,
    event_type: str,
    *,
    user_id: uuid.UUID | None = None,
    phone_attempted: str | None = None,
    ip_address: str | None = None,
    detail: str | None = None,
) -> None:
    entry = AuthAuditLog(
        user_id=user_id,
        phone_attempted=phone_attempted,
        event_type=event_type,
        ip_address=ip_address,
        detail=detail,
    )
    db.add(entry)
    await db.commit()
