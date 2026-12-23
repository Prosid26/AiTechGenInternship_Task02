"""FastAPI dependencies."""
from typing import Optional

from fastapi import Depends, Header, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.auth import (
    get_current_user,
    get_current_active_user,
    get_current_superuser,
    verify_api_key,
    require_api_key_scope,
    check_legacy_admin_key,
)
from app.core.config import settings
from app.models.user import User
from app.models.organization import Organization
from app.models.chatbot import Chatbot
from app.models.api_key import APIKey
from app.models.widget_key import WidgetKey
from app.models.enums import APIKeyScope


async def get_optional_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Get current user from cookie or bearer token, returning None if not authenticated."""
    from app.core.auth import ACCESS_TOKEN_COOKIE, oauth2_scheme, decode_token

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
    token = None
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header[7:]

    if token:
        token_data = decode_token(token)
        if token_data and token_data.type == "access":
            result = await db.execute(
                select(User).where(User.id == int(token_data.sub), User.is_active == True)
            )
            user = result.scalar_one_or_none()
            if user:
                return user

    return None


# Current user dependencies
async def get_current_user_dependency(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Get current authenticated user."""
    return current_user


async def get_current_superuser_dependency(
    current_user: User = Depends(get_current_superuser),
) -> User:
    """Get current superuser."""
    return current_user


# Organization dependencies
async def get_organization(
    organization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Organization:
    """Get organization and verify membership."""
    result = await db.execute(
        select(Organization).where(Organization.id == organization_id, Organization.is_active == True)
    )
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )

    # Check membership (unless superuser)
    if not current_user.is_superuser:
        from app.core.auth import get_organization_member
        from app.models.enums import UserRole

        member = await get_organization_member(organization_id, current_user.id, db)
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this organization",
            )

    return org


async def get_organization_admin(
    organization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Organization:
    """Get organization and verify admin role."""
    from app.core.auth import get_organization_member
    from app.models.enums import UserRole

    org = await get_organization(organization_id, current_user, db)

    if not current_user.is_superuser:
        member = await get_organization_member(organization_id, current_user.id, db)
        if not member or member.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required",
            )

    return org


# Chatbot dependencies
async def get_chatbot(
    chatbot_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Chatbot:
    """Get chatbot and verify access."""
    result = await db.execute(
        select(Chatbot).where(Chatbot.id == chatbot_id, Chatbot.is_active == True)
    )
    chatbot = result.scalar_one_or_none()
    if not chatbot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Chatbot not found"
        )

    # Check organization membership
    if not current_user.is_superuser:
        from app.core.auth import get_organization_member
        member = await get_organization_member(chatbot.organization_id, current_user.id, db)
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this organization",
            )

    return chatbot


async def get_chatbot_editor(
    chatbot_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Chatbot:
    """Get chatbot and verify editor role."""
    from app.core.auth import get_organization_member
    from app.models.enums import UserRole

    chatbot = await get_chatbot(chatbot_id, current_user, db)

    if not current_user.is_superuser:
        member = await get_organization_member(chatbot.organization_id, current_user.id, db)
        if not member or member.role not in [UserRole.OWNER, UserRole.ADMIN, UserRole.EDITOR]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Editor access required",
            )

    return chatbot


# API Key dependencies
async def get_api_key_dependency(
    api_key: APIKey = Depends(verify_api_key),
) -> APIKey:
    """Get verified API key."""
    return api_key


async def get_chat_api_key(
    api_key: APIKey = Depends(require_api_key_scope(APIKeyScope.CHAT)),
) -> APIKey:
    """Get API key with chat scope."""
    return api_key


async def get_ingestion_api_key(
    api_key: APIKey = Depends(require_api_key_scope(APIKeyScope.INGESTION)),
) -> APIKey:
    """Get API key with ingestion scope."""
    return api_key


async def get_admin_api_key(
    api_key: APIKey = Depends(require_api_key_scope(APIKeyScope.ADMIN)),
) -> APIKey:
    """Get API key with admin scope."""
    return api_key


# Widget key dependencies
async def get_widget_key(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> WidgetKey:
    """Get widget key from header or query param."""
    # Check header first
    public_key = request.headers.get("X-Widget-Key")
    if not public_key:
        public_key = request.query_params.get("widget_key")

    if not public_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Widget key required",
        )

    result = await db.execute(
        select(WidgetKey).where(
            WidgetKey.public_key == public_key,
            WidgetKey.is_active == True,
        )
    )
    widget_key = result.scalar_one_or_none()
    if not widget_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid widget key",
        )

    # Check allowed origins
    origin = request.headers.get("origin") or request.headers.get("referer")
    if origin and widget_key.allowed_origins != ["*"]:
        from urllib.parse import urlparse
        try:
            origin_host = urlparse(origin).netloc
            if origin_host not in widget_key.allowed_origins:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Origin not allowed",
                )
        except Exception:
            pass

    # Update last used
    from datetime import datetime, timezone
    widget_key.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    return widget_key


# Pagination dependencies
class PaginationParams:
    """Pagination parameters."""

    def __init__(self, skip: int = 0, limit: int = 20):
        self.skip = max(0, skip)
        self.limit = min(100, max(1, limit))


async def get_pagination(
    skip: int = 0, limit: int = 20
) -> PaginationParams:
    """Get pagination parameters."""
    return PaginationParams(skip=skip, limit=limit)


# Rate limiting key
async def get_rate_limit_key(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user),
    api_key: Optional[APIKey] = Depends(verify_api_key),
) -> str:
    """Get rate limit key."""
    if current_user:
        return f"user:{current_user.id}"
    if api_key:
        return f"apikey:{api_key.id}"
    # Fall back to IP
    forwarded = request.headers.get("X-Forwarded-For")
    ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
    return f"ip:{ip}"