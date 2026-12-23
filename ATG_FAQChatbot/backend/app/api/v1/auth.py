"""Authentication API routes."""
from datetime import datetime, timezone
from typing import  Optional

from fastapi import APIRouter, Depends, HTTPException, status, Request, Response, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    set_auth_cookies,
    clear_auth_cookies,
    create_user_session,
    refresh_access_token,
    revoke_refresh_token,
    revoke_all_user_sessions,
    create_password_reset_token_db,
    verify_password_reset_token,
    use_password_reset_token,
    revoke_password_reset_tokens,
    check_legacy_admin_key,
    TokenData,
)
from app.api.deps import get_current_active_user, get_current_superuser
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.models.password_reset import PasswordResetToken
from app.core.config import settings


router = APIRouter(prefix="/auth", tags=["auth"])


# Schemas
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: Optional[str] = None  # Can be in cookie or body


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool
    created_at: datetime
    last_login_at: Optional[datetime]

    class Config:
        from_attributes = True


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user."""
    # Check if user exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    response: Response,
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Login and return access token in HttpOnly cookie."""
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )

    # Update last login
    user.last_login_at = datetime.now(timezone.utc)
    await db.commit()

    # Create session with tokens
    access_token, refresh_token, _ = await create_user_session(user, db)

    # Set HttpOnly cookies
    set_auth_cookies(response, access_token, refresh_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout")
async def logout(
    response: Response,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Logout and revoke refresh token."""
    refresh_token = request.cookies.get("cfq_refresh_token")
    if refresh_token:
        await revoke_refresh_token(refresh_token, db)

    clear_auth_cookies(response)
    return {"message": "Logged out successfully"}


@router.post("/logout-all")
async def logout_all(
    response: Response,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Logout from all devices."""
    refresh_token = request.cookies.get("cfq_refresh_token") if 'request' in locals() else None
    await revoke_all_user_sessions(current_user.id, db, except_token=refresh_token)
    clear_auth_cookies(response)
    return {"message": "Logged out from all devices"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    response: Response,
    request: Request,
    refresh_request: RefreshRequest = None,
    db: AsyncSession = Depends(get_db),
):
    """Refresh access token using refresh token."""
    # Get refresh token from cookie or body
    refresh_token = refresh_request.refresh_token if refresh_request else None
    if not refresh_token:
        refresh_token = request.cookies.get("cfq_refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required",
        )

    result = await refresh_access_token(refresh_token, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    access_token, new_refresh_token, _ = result
    set_auth_cookies(response, access_token, new_refresh_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
):
    """Get current user information."""
    return current_user


@router.post("/password-reset/request")
async def request_password_reset(
    request_data: PasswordResetRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Request password reset token (returns token directly - no SMTP needed)."""
    result = await db.execute(select(User).where(User.email == request_data.email))
    user = result.scalar_one_or_none()

    # Always return success to prevent email enumeration
    if not user:
        return {"message": "If the email exists, a reset token has been generated"}

    # Get client info
    forwarded = request.headers.get("X-Forwarded-For")
    ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
    import hashlib
    ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:16]
    user_agent = request.headers.get("User-Agent")

    # Create reset token
    token, _ = await create_password_reset_token_db(
        user, db, ip_hash=ip_hash, user_agent=user_agent
    )

    # In development, return token directly
    # In production, this would be sent via email
    return {
        "message": "If the email exists, a reset token has been generated",
        "reset_token": token if settings.API_RELOAD else None,  # Only in dev
    }


@router.post("/password-reset/confirm")
async def confirm_password_reset(
    request_data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db),
):
    """Confirm password reset with token."""
    reset_token = await verify_password_reset_token(request_data.token, db)
    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    # Update password
    user = await db.get(User, reset_token.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found",
        )

    user.hashed_password = get_password_hash(request_data.new_password)
    await use_password_reset_token(reset_token, db)
    await revoke_password_reset_tokens(user.id, db)
    await revoke_all_user_sessions(user.id, db)

    return {"message": "Password reset successful"}


@router.post("/password-reset/verify-token")
async def verify_reset_token(
    token: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
):
    """Verify a password reset token without using it."""
    reset_token = await verify_password_reset_token(token, db)
    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )
    return {"valid": True, "email": (await db.get(User, reset_token.user_id)).email}


# Admin key login (for development)
@router.post("/admin-login", response_model=TokenResponse)
async def admin_login(
    response: Response,
    admin_key: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
):
    """Login with legacy admin key (development only)."""
    if not check_legacy_admin_key(admin_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin key",
        )

    # Get or create admin user
    result = await db.execute(select(User).where(User.is_superuser == True))
    admin_user = result.scalar_one_or_none()

    if not admin_user:
        admin_user = User(
            email="admin@citefaq.local",
            hashed_password=get_password_hash("admin"),
            full_name="Admin",
            is_superuser=True,
            is_active=True,
        )
        db.add(admin_user)
        await db.commit()
        await db.refresh(admin_user)

    access_token, refresh_token, _ = await create_user_session(admin_user, db)
    set_auth_cookies(response, access_token, refresh_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )