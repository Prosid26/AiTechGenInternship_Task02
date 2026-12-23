"""Chatbots API routes."""
from typing import  List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_chatbot, get_chatbot_editor
from app.services.workspace_service import WorkspaceService
from app.models.chatbot import Chatbot
from app.models.widget_key import WidgetKey
from app.models.user import User
from app.models.enums import ContentStatus


router = APIRouter(prefix="/chatbots", tags=["chatbots"])


# Schemas
class ChatbotCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None


class ChatbotUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    allowed_domains: Optional[List[str]] = None
    system_prompt: Optional[str] = None
    default_language: Optional[str] = None
    response_length: Optional[str] = None
    retrieval_mode: Optional[str] = None
    similarity_threshold: Optional[float] = None
    max_results: Optional[int] = None
    enable_contradiction_detection: Optional[bool] = None
    enforce_freshness: Optional[bool] = None
    content_ttl_days: Optional[int] = None
    widget_primary_color: Optional[str] = None
    widget_position: Optional[str] = None
    widget_theme: Optional[str] = None
    widget_title: Optional[str] = None
    widget_welcome_message: Optional[str] = None
    widget_show_powered_by: Optional[bool] = None
    rate_limit_per_minute: Optional[int] = None
    rate_limit_per_day: Optional[int] = None


class ChatbotResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    is_active: bool
    organization_id: int
    created_at: str
    updated_at: str
    allowed_domains: List[str]
    system_prompt: Optional[str]
    retrieval_mode: str
    similarity_threshold: float
    max_results: int
    widget_primary_color: str
    widget_position: str
    widget_theme: str
    widget_title: str
    widget_welcome_message: str

    class Config:
        from_attributes = True


class WidgetKeyCreate(BaseModel):
    name: str


class WidgetKeyResponse(BaseModel):
    id: int
    public_key: str
    name: str
    is_active: bool
    created_at: str
    last_used_at: Optional[str]
    rate_limit_per_minute: int
    rate_limit_per_day: int
    allowed_origins: List[str]

    class Config:
        from_attributes = True


@router.post("", response_model=ChatbotResponse, status_code=status.HTTP_201_CREATED)
async def create_chatbot(
    chatbot_data: ChatbotCreate,
    organization_id: int = Query(..., description="Organization ID"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chatbot in an organization."""
    from app.api.deps import get_organization_admin
    from app.models.organization import Organization

    # Verify admin access to organization
    org = await get_organization_admin(organization_id, current_user, db)

    service = WorkspaceService(db)

    # Check slug availability
    existing = await service.get_chatbot_by_slug(organization_id, chatbot_data.slug)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug already taken in this organization",
        )

    chatbot = await service.create_chatbot(
        organization_id=organization_id,
        name=chatbot_data.name,
        slug=chatbot_data.slug,
        description=chatbot_data.description,
    )

    return chatbot


@router.get("", response_model=List[ChatbotResponse])
async def list_chatbots(
    organization_id: int = Query(..., description="Organization ID"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List chatbots in an organization."""
    from app.api.deps import get_organization
    org = await get_organization(organization_id, current_user, db)

    service = WorkspaceService(db)
    chatbots = await service.list_chatbots(organization_id)
    return chatbots


@router.get("/{chatbot_id}", response_model=ChatbotResponse)
async def get_chatbot_endpoint(
    chatbot: Chatbot = Depends(get_chatbot),
):
    """Get chatbot by ID."""
    return chatbot


@router.patch("/{chatbot_id}", response_model=ChatbotResponse)
async def update_chatbot(
    chatbot_id: int,
    chatbot_data: ChatbotUpdate,
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Update chatbot (editor+)."""
    service = WorkspaceService(db)
    chatbot = await service.update_chatbot(
        chatbot_id=chatbot_id,
        name=chatbot_data.name,
        description=chatbot_data.description,
        is_active=chatbot_data.is_active,
        allowed_domains=chatbot_data.allowed_domains,
        system_prompt=chatbot_data.system_prompt,
        default_language=chatbot_data.default_language,
        response_length=chatbot_data.response_length,
        retrieval_mode=chatbot_data.retrieval_mode,
        similarity_threshold=chatbot_data.similarity_threshold,
        max_results=chatbot_data.max_results,
        enable_contradiction_detection=chatbot_data.enable_contradiction_detection,
        enforce_freshness=chatbot_data.enforce_freshness,
        content_ttl_days=chatbot_data.content_ttl_days,
        widget_primary_color=chatbot_data.widget_primary_color,
        widget_position=chatbot_data.widget_position,
        widget_theme=chatbot_data.widget_theme,
        widget_title=chatbot_data.widget_title,
        widget_welcome_message=chatbot_data.widget_welcome_message,
        widget_show_powered_by=chatbot_data.widget_show_powered_by,
        rate_limit_per_minute=chatbot_data.rate_limit_per_minute,
        rate_limit_per_day=chatbot_data.rate_limit_per_day,
    )
    return chatbot


@router.delete("/{chatbot_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chatbot(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Delete chatbot (admin only)."""
    from app.api.deps import get_organization_admin
    await get_organization_admin(chatbot.organization_id, chatbot, db)  # Reuse for admin check

    service = WorkspaceService(db)
    await service.delete_chatbot(chatbot_id)


# Widget Keys
@router.post("/{chatbot_id}/widget-keys", response_model=WidgetKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_widget_key(
    chatbot_id: int,
    key_data: WidgetKeyCreate,
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Create a widget key for public embedding."""
    service = WorkspaceService(db)
    public_key, secret_key = await service.create_widget_key(chatbot_id, key_data.name)

    # Get the created key
    result = await db.execute(
        select(WidgetKey).where(WidgetKey.public_key == public_key)
    )
    widget_key = result.scalar_one()

    return WidgetKeyResponse(
        id=widget_key.id,
        public_key=widget_key.public_key,
        name=widget_key.name,
        is_active=widget_key.is_active,
        created_at=widget_key.created_at.isoformat(),
        last_used_at=widget_key.last_used_at.isoformat() if widget_key.last_used_at else None,
        rate_limit_per_minute=widget_key.rate_limit_per_minute,
        rate_limit_per_day=widget_key.rate_limit_per_day,
        allowed_origins=widget_key.allowed_origins,
    )


@router.get("/{chatbot_id}/widget-keys", response_model=List[WidgetKeyResponse])
async def list_widget_keys(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    db: AsyncSession = Depends(get_db),
):
    """List widget keys for a chatbot."""
    service = WorkspaceService(db)
    keys = await service.list_widget_keys(chatbot_id)
    return keys


@router.delete("/{chatbot_id}/widget-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_widget_key(
    chatbot_id: int,
    key_id: int,
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Revoke a widget key."""
    service = WorkspaceService(db)
    success = await service.revoke_widget_key(key_id, chatbot_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Widget key not found",
        )