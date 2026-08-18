"""
Auth dependencies — Phase 5.2.

IMPORTANT: Before dropping this in, check whether app/api/deps.py (or similar)
already exists in the project — the existing 403-on-farmer-token behavior on
GET /reports means SOME version of this already exists somewhere. If it does,
merge this logic into the existing file instead of creating a duplicate/
conflicting one.
"""
import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import decode_token, get_user_by_id
from app.services.rate_limiter import RateLimiter
from app.services.redis_client import get_redis

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Decodes the JWT from the Authorization header, loads the real user from the
    DB (not just trusting the token's claims blindly), and returns it.
    Raises 401 if the token is invalid/expired, or the user no longer exists.
    """
    token = credentials.credentials
    try:
        payload = decode_token(token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    user = await get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
        )

    return user


def require_role(*allowed_roles: str):
    """
    Dependency factory — use like: Depends(require_role("official", "admin"))
    on any route that should only be reachable by those roles. Checks the
    REAL role from the database (via get_current_user), not a role claim
    the client could tamper with.

    Example usage in a router:
        @router.get("/reports")
        async def list_reports(user: User = Depends(require_role("official", "admin"))):
            ...
    """
    async def _check(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires one of these roles: {', '.join(allowed_roles)}.",
            )
        return user

    return _check


# Convenience shortcuts for the most common checks:
require_farmer = require_role("farmer")
require_official = require_role("official", "admin")  # admins can also act as officials
require_admin = require_role("admin")


def rate_limit(scope: str, limit: int, window_seconds: int):
    """
    Dependency factory — plain IP-based throttle for endpoints that don't
    need the attempt-tracking + lockout behavior /login has (5.3.3), just a
    simple "no more than N per window" guard against spam/abuse.

    Example usage in a router:
        @router.post("/register", dependencies=[Depends(rate_limit("register", 5, 3600))])
        async def register(...): ...
    """
    async def _check(request: Request, redis: Redis = Depends(get_redis)) -> None:
        limiter = RateLimiter(redis)
        ip = request.client.host if request.client else "unknown"
        result = await limiter.hit(scope, ip, limit=limit, window_seconds=window_seconds)
        if not result.allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": str(result.retry_after)},
            )

    return _check
