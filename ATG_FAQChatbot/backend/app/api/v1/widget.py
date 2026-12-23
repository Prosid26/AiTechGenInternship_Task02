"""Widget API routes for public chatbot embedding."""
from typing import  Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_widget_key
from app.models.widget_key import WidgetKey
from app.models.chatbot import Chatbot


router = APIRouter(prefix="/widget", tags=["widget"])


class WidgetConfigResponse(BaseModel):
    """Widget configuration for embedding."""
    chatbot_id: int
    public_key: str
    title: str
    welcome_message: str
    primary_color: str
    position: str
    theme: str
    show_powered_by: bool
    api_url: str

    class Config:
        from_attributes = True


@router.get("/config", response_model=WidgetConfigResponse)
async def get_widget_config(
    request: Request,
    widget_key: WidgetKey = Depends(get_widget_key),
    db: AsyncSession = Depends(get_db),
):
    """Get widget configuration for embedding."""
    # Get chatbot
    from sqlalchemy import select
    result = await db.execute(
        select(Chatbot).where(Chatbot.id == widget_key.chatbot_id)
    )
    chatbot = result.scalar_one_or_none()
    if not chatbot or not chatbot.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chatbot not found",
        )

    # Use widget key overrides or chatbot defaults
    title = widget_key.widget_title or chatbot.widget_title
    welcome_message = widget_key.widget_welcome_message or chatbot.widget_welcome_message
    primary_color = widget_key.widget_primary_color or chatbot.widget_primary_color
    position = widget_key.widget_position or chatbot.widget_position
    theme = widget_key.widget_theme or chatbot.widget_theme

    # Build API URL
    base_url = str(request.base_url).rstrip("/")
    api_url = f"{base_url}/api/v1"

    return WidgetConfigResponse(
        chatbot_id=chatbot.id,
        public_key=widget_key.public_key,
        title=title,
        welcome_message=welcome_message,
        primary_color=primary_color,
        position=position,
        theme=theme,
        show_powered_by=chatbot.widget_show_powered_by,
        api_url=api_url,
    )


@router.get("/chatbots/{chatbot_id}/config")
async def get_widget_config_by_chatbot(
    chatbot_id: int,
    request: Request,
    public_key: str = Query(..., description="Widget public key"),
    db: AsyncSession = Depends(get_db),
):
    """Get widget configuration by chatbot ID and public key."""
    result = await db.execute(
        select(WidgetKey).where(
            WidgetKey.public_key == public_key,
            WidgetKey.chatbot_id == chatbot_id,
            WidgetKey.is_active == True,
        )
    )
    widget_key = result.scalar_one_or_none()
    if not widget_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid widget key",
        )

    # Get chatbot
    result = await db.execute(
        select(Chatbot).where(Chatbot.id == chatbot_id)
    )
    chatbot = result.scalar_one_or_none()
    if not chatbot or not chatbot.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chatbot not found",
        )

    title = widget_key.widget_title or chatbot.widget_title
    welcome_message = widget_key.widget_welcome_message or chatbot.widget_welcome_message
    primary_color = widget_key.widget_primary_color or chatbot.widget_primary_color
    position = widget_key.widget_position or chatbot.widget_position
    theme = widget_key.widget_theme or chatbot.widget_theme

    base_url = str(request.base_url).rstrip("/")
    api_url = f"{base_url}/api/v1"

    return WidgetConfigResponse(
        chatbot_id=chatbot.id,
        public_key=widget_key.public_key,
        title=title,
        welcome_message=welcome_message,
        primary_color=primary_color,
        position=position,
        theme=theme,
        show_powered_by=chatbot.widget_show_powered_by,
        api_url=api_url,
    )