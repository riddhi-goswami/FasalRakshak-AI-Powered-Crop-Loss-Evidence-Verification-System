"""
Auth endpoints — extended per Decision 4 (yes, add register + login).
POST /api/auth/register — creates a new user account.
POST /api/auth/login    — validates credentials and returns JWT.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.common import StandardResponse
from app.services.auth_service import (
    create_user,
    create_access_token,
    get_user_by_phone,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=StandardResponse[TokenResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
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
        role=body.role,
        language=body.language,
    )
    token = create_access_token(user.id, user.role, user.name)
    return StandardResponse(
        status="success",
        data=TokenResponse(
            access_token=token,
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
    token = create_access_token(user.id, user.role, user.name)
    return StandardResponse(
        status="success",
        data=TokenResponse(
            access_token=token,
            role=user.role,
            user_id=str(user.id),
            name=user.name,
        ),
    )
