"""Authentication and authorization core module."""
from datetime import datetime, timedelta, timezone
from typing import  Optional, List
from functools import wraps

from fastapi import Depends, HTTPException, status, Request, Response
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_token,
    verify_token_hash,
    create_password_reset_token,
    TokenData,
)
from app.models.user import User
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.chatbot import Chatbot
from app.models.api_key import APIKey
from app.models.refresh_token import RefreshToken
from app.models.password_reset import PasswordResetToken
from app.models.enums import UserRole, APIKeyScope

# OAuth2 scheme for bearer tokens (used by API keys)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Cookie names
ACCESS_TOKEN_COOKIE = "cfq_access_token"
REFRESH_TOKEN_COOKIE = "cfq_refresh_token"


async def get_current_user_from_cookie(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from HttpOnly cookie."""
    token = request.cookies.get(ACCESS_TOKEN_COOKIE)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = decode_token(token)
    if not token_data or token_data.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(
        select(User).where(User.id == int(token_data.sub), User.is_active == True)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_user_from_bearer(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from bearer token (for API keys)."""
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = decode_token(token)
    if not token_data or token_data.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(
        select(User).where(User.id == int(token_data.sub), User.is_active == True)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    """Get current user from cookie or bearer token."""
    # Try cookie first
    cookie_token = request.cookies.get(ACCESS_TOKEN_COOKIE)
    if cookie_token:
        token_data = decode_token(cookie_token)
        if token_data and token_data.type == "access":
            result = await db.execute(
                select(User).where(User.id == int(token_data.sub), User.is_active == True)
            )
            user = result.scalar_one_or_none()
            if user:
                return user

    # Fall back to bearer token
    if token:
        token_data = decode_token(token)
        if token_data and token_data.type == "access":
            result = await db.execute(
                select(User).where(User.id == int(token_data.sub), User.is_active == True)
            )
            user = result.scalar_one_or_none()
            if user:
                return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Get current superuser."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions"
        )
    return current_user


async def get_organization_member(
    organization_id: int,
    user_id: int,
    db: AsyncSession,
) -> Optional[OrganizationMember]:
    """Get organization membership."""
    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def require_organization_role(
    organization_id: int,
    required_roles: List[UserRole],
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationMember:
    """Require specific organization role."""
    member = await get_organization_member(organization_id, current_user.id, db)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this organization",
        )
    if member.role not in required_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Required role: {[r.value for r in required_roles]}",
        )
    return member


def require_roles(*roles: UserRole):
    """Decorator to require specific organization roles."""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This would need to be implemented based on how org_id is passed
            return await func(*args, **kwargs)

        return wrapper

    return decorator


async def verify_api_key(
    api_key: str = Depends(api_key_header),
    db: AsyncSession = Depends(get_db),
) -> APIKey:
    """Verify API key from header."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required",
        )

    key_hash = hash_token(api_key)
    result = await db.execute(
        select(APIKey).where(APIKey.key_hash == key_hash, APIKey.is_active == True)
    )
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    # Check expiration
    if key.expires_at and key.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key expired",
        )

    # Check revocation
    if key.revoked_at:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key revoked",
        )

    # Update last used
    key.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    return key


def require_api_key_scope(required_scope: APIKeyScope):
    """Dependency factory for requiring specific API key scope."""
    async def dependency(api_key: APIKey = Depends(verify_api_key)) -> APIKey:
        if required_scope not in api_key.scopes and APIKeyScope.ADMIN not in api_key.scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required scope: {required_scope.value}",
            )
        return api_key
    return dependency


def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    """Set HttpOnly auth cookies."""
    response.set_cookie(
        key=ACCESS_TOKEN_COOKIE,
        value=access_token,
        httponly=True,
        secure=not settings.API_RELOAD,  # Secure in production
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )
    response.set_cookie(
        key=REFRESH_TOKEN_COOKIE,
        value=refresh_token,
        httponly=True,
        secure=not settings.API_RELOAD,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    """Clear auth cookies."""
    response.delete_cookie(ACCESS_TOKEN_COOKIE, path="/")
    response.delete_cookie(REFRESH_TOKEN_COOKIE, path="/")


async def create_user_session(
    user: User,
    db: AsyncSession,
    user_agent: Optional[str] = None,
    ip_hash: Optional[str] = None,
    device_fingerprint: Optional[str] = None,
) -> tuple[str, str, RefreshToken]:
    """Create a new user session with access and refresh tokens."""
    # Create access token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "org_id": None,  # Will be set based on context
        }
    )

    # Create refresh token
    refresh_token = create_refresh_token(
        data={"sub": str(user.id)}
    )

    # Store refresh token hash
    refresh_token_hash = hash_token(refresh_token)
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    refresh_token_obj = RefreshToken(
        token_hash=refresh_token_hash,
        user_id=user.id,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_hash=ip_hash,
        device_fingerprint=device_fingerprint,
    )
    db.add(refresh_token_obj)
    await db.commit()
    await db.refresh(refresh_token_obj)

    return access_token, refresh_token, refresh_token_obj


async def refresh_access_token(
    refresh_token: str,
    db: AsyncSession,
) -> Optional[tuple[str, str, RefreshToken]]:
    """Refresh access token using refresh token."""
    token_hash = hash_token(refresh_token)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(timezone.utc),
        )
    )
    stored_token = result.scalar_one_or_none()
    if not stored_token:
        return None

    # Get user
    result = await db.execute(
        select(User).where(User.id == stored_token.user_id, User.is_active == True)
    )
    user = result.scalar_one_or_none()
    if not user:
        return None

    # Revoke old refresh token
    stored_token.revoked_at = datetime.now(timezone.utc)

    # Create new tokens
    access_token, new_refresh_token, new_refresh_token_obj = await create_user_session(
        user, db, stored_token.user_agent, stored_token.ip_hash, stored_token.device_fingerprint
    )

    # Link old to new
    new_refresh_token_obj.replaced_by = stored_token.id
    await db.commit()

    return access_token, new_refresh_token, new_refresh_token_obj


async def revoke_refresh_token(
    refresh_token: str,
    db: AsyncSession,
) -> bool:
    """Revoke a refresh token."""
    token_hash = hash_token(refresh_token)
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    stored_token = result.scalar_one_or_none()
    if stored_token:
        stored_token.revoked_at = datetime.now(timezone.utc)
        await db.commit()
        return True
    return False


async def revoke_all_user_sessions(
    user_id: int,
    db: AsyncSession,
    except_token: Optional[str] = None,
) -> int:
    """Revoke all refresh tokens for a user."""
    token_hash = hash_token(except_token) if except_token else None
    query = select(RefreshToken).where(
        RefreshToken.user_id == user_id,
        RefreshToken.revoked_at.is_(None),
    )
    if token_hash:
        query = query.where(RefreshToken.token_hash != token_hash)

    result = await db.execute(query)
    tokens = result.scalars().all()

    count = 0
    for token in tokens:
        token.revoked_at = datetime.now(timezone.utc)
        count += 1

    await db.commit()
    return count


async def create_password_reset_token_db(
    user: User,
    db: AsyncSession,
    ip_hash: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> tuple[str, PasswordResetToken]:
    """Create a password reset token."""
    token, token_hash = create_password_reset_token()
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    reset_token = PasswordResetToken(
        token_hash=token_hash,
        user_id=user.id,
        expires_at=expires_at,
        ip_hash=ip_hash,
        user_agent=user_agent,
    )
    db.add(reset_token)
    await db.commit()
    await db.refresh(reset_token)

    return token, reset_token


async def verify_password_reset_token(
    token: str,
    db: AsyncSession,
) -> Optional[PasswordResetToken]:
    """Verify a password reset token."""
    token_hash = hash_token(token)
    result = await db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.revoked_at.is_(None),
            PasswordResetToken.expires_at > datetime.now(timezone.utc),
        )
    )
    return result.scalar_one_or_none()


async def use_password_reset_token(
    reset_token: PasswordResetToken,
    db: AsyncSession,
) -> None:
    """Mark a password reset token as used."""
    reset_token.used_at = datetime.now(timezone.utc)
    await db.commit()


async def revoke_password_reset_tokens(
    user_id: int,
    db: AsyncSession,
) -> int:
    """Revoke all password reset tokens for a user."""
    result = await db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.user_id == user_id,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.revoked_at.is_(None),
        )
    )
    tokens = result.scalars().all()

    count = 0
    for token in tokens:
        token.revoked_at = datetime.now(timezone.utc)
        count += 1

    await db.commit()
    return count


def check_legacy_admin_key(api_key: Optional[str]) -> bool:
    """Check if legacy admin key is valid."""
    if not settings.ENABLE_LEGACY_ADMIN_KEY or not settings.ADMIN_KEY:
        return False
    if not api_key:
        return False
    import hmac
    return hmac.compare_digest(api_key, settings.ADMIN_KEY)