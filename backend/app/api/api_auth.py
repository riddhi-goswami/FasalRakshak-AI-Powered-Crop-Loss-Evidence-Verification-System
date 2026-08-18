"""
Auth endpoints.
POST /api/auth/register       — creates a FARMER account only (public).
POST /api/auth/login          — validates credentials, returns JWT + refresh token.
POST /api/auth/refresh        — exchanges refresh token for new access token.
POST /api/auth/logout         — revokes a refresh token.
POST /api/auth/admin/users    — NEW (Phase 5.2): admin-only, creates official/admin accounts.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AdminCreateUserRequest,
    LoginRequest,
    LogoutRequest,
    RefreshTokenRequest,
    RefreshTokenResponse,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.common import StandardResponse
from app.services.auth_service import (
    create_access_token,
    create_refresh_token,
    create_user,
    get_user_by_id,
    get_user_by_phone,
    revoke_refresh_token,
    verify_and_get_refresh_token,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=StandardResponse[TokenResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    Public registration — ALWAYS creates a farmer account. There is no way to
    request a different role through this endpoint (see AdminCreateUserRequest
    for how official/admin accounts get created).
    """
    existing = await get_user_by_phone(db, body.phone)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this phone number already exists.",
        )
    user = await create_user(
        db,
        name=body.name,
        phone=body.phone,
        password=body.password,
        role="farmer",  # HARDCODED — not taken from the request body anymore.
        language=body.language,
    )
    access_token = create_access_token(user.id, user.role, user.name)
    refresh_token = await create_refresh_token(db, user.id)
    return StandardResponse(
        status="success",
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            role=user.role,
            user_id=str(user.id),
            name=user.name,
        ),
    )


@router.post("/login", response_model=StandardResponse[TokenResponse])
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_phone(db, body.phone)
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password.",
        )
    access_token = create_access_token(user.id, user.role, user.name)
    refresh_token = await create_refresh_token(db, user.id)
    return StandardResponse(
        status="success",
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            role=user.role,
            user_id=str(user.id),
            name=user.name,
        ),
    )


@router.post("/refresh", response_model=StandardResponse[RefreshTokenResponse])
async def refresh(body: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    record = await verify_and_get_refresh_token(db, body.refresh_token)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid, expired, or revoked refresh token. Please log in again.",
        )

    user = await get_user_by_id(db, record.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
        )

    await revoke_refresh_token(db, body.refresh_token)
    new_access_token = create_access_token(user.id, user.role, user.name)
    new_refresh_token = await create_refresh_token(db, user.id)

    return StandardResponse(
        status="success",
        data=RefreshTokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
        ),
    )


@router.post("/logout", response_model=StandardResponse[dict])
async def logout(body: LogoutRequest, db: AsyncSession = Depends(get_db)):
    await revoke_refresh_token(db, body.refresh_token)
    return StandardResponse(status="success", data={"message": "Logged out."})


@router.post(
    "/admin/users",
    response_model=StandardResponse[TokenResponse],
    status_code=status.HTTP_201_CREATED,
)
async def admin_create_user(
    body: AdminCreateUserRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),  # <-- only an authenticated admin can call this
):
    """
    NEW (Phase 5.2). Creates an OFFICIAL or ADMIN account. Only callable by an
    already-authenticated admin — enforced by the require_admin dependency,
    which checks the caller's REAL role from the database via their JWT.
    """
    existing = await get_user_by_phone(db, body.phone)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this phone number already exists.",
        )
    user = await create_user(
        db,
        name=body.name,
        phone=body.phone,
        password=body.password,
        role=body.role,  # 'official' or 'admin' — validated by AdminCreateUserRequest
        language=body.language,
    )
    access_token = create_access_token(user.id, user.role, user.name)
    refresh_token = await create_refresh_token(db, user.id)
    return StandardResponse(
        status="success",
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            role=user.role,
            user_id=str(user.id),
            name=user.name,
        ),
    )
