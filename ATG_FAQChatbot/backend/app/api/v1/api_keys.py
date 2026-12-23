"""API Keys management routes."""
from typing import  List, Optional
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_organization_admin, get_admin_api_key
from app.core.security import generate_api_key, hash_token
from app.models.api_key import APIKey
from app.models.organization import Organization
from app.models.user import User
from app.models.enums import APIKeyScope


router = APIRouter(prefix="/api-keys", tags=["api-keys"])


# Schemas
class APIKeyCreate(BaseModel):
    name: str
    scopes: List[APIKeyScope] = [APIKeyScope.READ]
    chatbot_id: Optional[int] = None
    expires_in_days: Optional[int] = None
    rate_limit_per_minute: int = 60
    rate_limit_per_day: int = 10000
    allowed_ips: Optional[List[str]] = None


class APIKeyResponse(BaseModel):
    id: int
    name: str
    key_prefix: str
    scopes: List[APIKeyScope]
    is_active: bool
    organization_id: int
    chatbot_id: Optional[int]
    created_at: str
    updated_at: str
    last_used_at: Optional[str]
    expires_at: Optional[str]
    revoked_at: Optional[str]
    rate_limit_per_minute: int
    rate_limit_per_day: int
    allowed_ips: Optional[List[str]]

    class Config:
        from_attributes = True


class APIKeyCreateResponse(BaseModel):
    api_key: str  # Only returned once!
    key_info: APIKeyResponse


@router.post("/organizations/{org_id}", response_model=APIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    org_id: int,
    key_data: APIKeyCreate,
    org: Organization = Depends(get_organization_admin),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key (admin only)."""
    # Verify chatbot belongs to organization if provided
    if key_data.chatbot_id:
        from app.models.chatbot import Chatbot
        result = await db.execute(
            select(Chatbot).where(
                Chatbot.id == key_data.chatbot_id,
                Chatbot.organization_id == org_id,
            )
        )
        chatbot = result.scalar_one_or_none()
        if not chatbot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chatbot not found in this organization",
            )

    # Generate key
    raw_key = generate_api_key()
    key_hash = hash_token(raw_key)
    key_prefix = raw_key[:12]  # First 12 chars for identification

    # Calculate expiration
    expires_at = None
    if key_data.expires_in_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=key_data.expires_in_days)

    api_key = APIKey(
        name=key_data.name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        scopes=key_data.scopes,
        organization_id=org_id,
        chatbot_id=key_data.chatbot_id,
        created_by=current_user.id,
        expires_at=expires_at,
        rate_limit_per_minute=key_data.rate_limit_per_minute,
        rate_limit_per_day=key_data.rate_limit_per_day,
        allowed_ips=key_data.allowed_ips,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return APIKeyCreateResponse(
        api_key=raw_key,  # Only time the full key is returned
        key_info=APIKeyResponse.from_orm(api_key),
    )


@router.get("/organizations/{org_id}", response_model=List[APIKeyResponse])
async def list_api_keys(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db),
):
    """List API keys for an organization."""
    stmt = select(APIKey).where(APIKey.organization_id == org_id)
    if active_only:
        stmt = stmt.where(APIKey.is_active == True)
    stmt = stmt.order_by(APIKey.created_at.desc())

    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/organizations/{org_id}/{key_id}", response_model=APIKeyResponse)
async def get_api_key(
    org_id: int,
    key_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get API key details (without the actual key)."""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.organization_id == org_id,
        )
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )
    return api_key


@router.patch("/organizations/{org_id}/{key_id}", response_model=APIKeyResponse)
async def update_api_key(
    org_id: int,
    key_id: int,
    is_active: Optional[bool] = None,
    scopes: Optional[List[APIKeyScope]] = None,
    rate_limit_per_minute: Optional[int] = None,
    rate_limit_per_day: Optional[int] = None,
    allowed_ips: Optional[List[str]] = None,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update API key settings."""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.organization_id == org_id,
        )
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )

    if is_active is not None:
        api_key.is_active = is_active
    if scopes is not None:
        api_key.scopes = scopes
    if rate_limit_per_minute is not None:
        api_key.rate_limit_per_minute = rate_limit_per_minute
    if rate_limit_per_day is not None:
        api_key.rate_limit_per_day = rate_limit_per_day
    if allowed_ips is not None:
        api_key.allowed_ips = allowed_ips

    await db.commit()
    await db.refresh(api_key)
    return api_key


@router.post("/organizations/{org_id}/{key_id}/revoke", response_model=APIKeyResponse)
async def revoke_api_key(
    org_id: int,
    key_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Revoke an API key."""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.organization_id == org_id,
        )
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )

    api_key.is_active = False
    api_key.revoked_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(api_key)
    return api_key


@router.delete("/organizations/{org_id}/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    org_id: int,
    key_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete an API key permanently."""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.organization_id == org_id,
        )
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )

    await db.delete(api_key)
    await db.commit()