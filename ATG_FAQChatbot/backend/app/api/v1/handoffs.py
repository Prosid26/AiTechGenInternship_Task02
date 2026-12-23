"""Support handoff API routes."""
from typing import  List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_chatbot, get_widget_key, get_organization_admin
from app.models.handoff import HandoffTicket
from app.models.chatbot import Chatbot
from app.models.organization import Organization
from app.models.widget_key import WidgetKey
from app.models.enums import HandoffStatus, HandoffPriority
from app.models.user import User


router = APIRouter(prefix="/handoffs", tags=["handoffs"])


# Schemas
class HandoffCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: HandoffPriority = HandoffPriority.MEDIUM
    session_id: Optional[int] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    user_question: Optional[str] = None
    bot_response: Optional[str] = None
    tags: Optional[List[str]] = None


class HandoffUpdate(BaseModel):
    status: Optional[HandoffStatus] = None
    priority: Optional[HandoffPriority] = None
    assigned_to: Optional[int] = None
    resolution: Optional[str] = None
    resolution_summary: Optional[str] = None
    tags: Optional[List[str]] = None


class HandoffResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: HandoffStatus
    priority: HandoffPriority
    chatbot_id: int
    session_id: Optional[int]
    created_by: Optional[int]
    assigned_to: Optional[int]
    created_at: str
    updated_at: str
    resolved_at: Optional[str]
    contact_name: Optional[str]
    contact_email: Optional[str]
    tags: Optional[List[str]]

    class Config:
        from_attributes = True


@router.post("/chatbots/{chatbot_id}", response_model=HandoffResponse, status_code=status.HTTP_201_CREATED)
async def create_handoff(
    chatbot_id: int,
    handoff_data: HandoffCreate,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: Optional[User] = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a handoff ticket (authenticated user)."""
    handoff = HandoffTicket(
        title=handoff_data.title,
        description=handoff_data.description,
        priority=handoff_data.priority,
        chatbot_id=chatbot_id,
        session_id=handoff_data.session_id,
        created_by=current_user.id if current_user else None,
        contact_name=handoff_data.contact_name,
        contact_email=handoff_data.contact_email,
        contact_phone=handoff_data.contact_phone,
        user_question=handoff_data.user_question,
        bot_response=handoff_data.bot_response,
        tags=handoff_data.tags,
    )
    db.add(handoff)
    await db.commit()
    await db.refresh(handoff)
    return handoff


@router.post("/widget/chatbots/{chatbot_id}", response_model=HandoffResponse, status_code=status.HTTP_201_CREATED)
async def widget_create_handoff(
    chatbot_id: int,
    handoff_data: HandoffCreate,
    widget_key: WidgetKey = Depends(get_widget_key),
    db: AsyncSession = Depends(get_db),
):
    """Create a handoff ticket from widget (public)."""
    if widget_key.chatbot_id != chatbot_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Widget key not valid for this chatbot",
        )

    handoff = HandoffTicket(
        title=handoff_data.title,
        description=handoff_data.description,
        priority=handoff_data.priority,
        chatbot_id=chatbot_id,
        session_id=handoff_data.session_id,
        contact_name=handoff_data.contact_name,
        contact_email=handoff_data.contact_email,
        contact_phone=handoff_data.contact_phone,
        user_question=handoff_data.user_question,
        bot_response=handoff_data.bot_response,
        tags=handoff_data.tags,
    )
    db.add(handoff)
    await db.commit()
    await db.refresh(handoff)
    return handoff


@router.get("/chatbots/{chatbot_id}", response_model=List[HandoffResponse])
async def list_handoffs(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    status: Optional[HandoffStatus] = Query(None),
    priority: Optional[HandoffPriority] = Query(None),
    assigned_to: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List handoff tickets for a chatbot."""
    stmt = select(HandoffTicket).where(HandoffTicket.chatbot_id == chatbot_id)
    if status:
        stmt = stmt.where(HandoffTicket.status == status)
    if priority:
        stmt = stmt.where(HandoffTicket.priority == priority)
    if assigned_to:
        stmt = stmt.where(HandoffTicket.assigned_to == assigned_to)
    stmt = stmt.order_by(HandoffTicket.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/organizations/{org_id}", response_model=List[HandoffResponse])
async def list_org_handoffs(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    chatbot_id: Optional[int] = Query(None),
    status: Optional[HandoffStatus] = Query(None),
    priority: Optional[HandoffPriority] = Query(None),
    assigned_to: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List handoff tickets for an organization."""
    stmt = select(HandoffTicket).join(Chatbot).where(Chatbot.organization_id == org_id)
    if chatbot_id:
        stmt = stmt.where(HandoffTicket.chatbot_id == chatbot_id)
    if status:
        stmt = stmt.where(HandoffTicket.status == status)
    if priority:
        stmt = stmt.where(HandoffTicket.priority == priority)
    if assigned_to:
        stmt = stmt.where(HandoffTicket.assigned_to == assigned_to)
    stmt = stmt.order_by(HandoffTicket.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{handoff_id}", response_model=HandoffResponse)
async def get_handoff(
    handoff_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot),
    db: AsyncSession = Depends(get_db),
):
    """Get handoff ticket by ID."""
    result = await db.execute(
        select(HandoffTicket).where(
            HandoffTicket.id == handoff_id,
            HandoffTicket.chatbot_id == chatbot_id,
        )
    )
    handoff = result.scalar_one_or_none()
    if not handoff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Handoff ticket not found",
        )
    return handoff


@router.patch("/{handoff_id}", response_model=HandoffResponse)
async def update_handoff(
    handoff_id: int,
    handoff_data: HandoffUpdate,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update handoff ticket."""
    result = await db.execute(
        select(HandoffTicket).where(
            HandoffTicket.id == handoff_id,
            HandoffTicket.chatbot_id == chatbot_id,
        )
    )
    handoff = result.scalar_one_or_none()
    if not handoff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Handoff ticket not found",
        )

    if handoff_data.status is not None:
        handoff.status = handoff_data.status
        if handoff_data.status == HandoffStatus.RESOLVED and not handoff.resolved_at:
            handoff.resolved_at = datetime.now(timezone.utc)
        elif handoff_data.status == HandoffStatus.CLOSED and not handoff.closed_at:
            handoff.closed_at = datetime.now(timezone.utc)
    if handoff_data.priority is not None:
        handoff.priority = handoff_data.priority
    if handoff_data.assigned_to is not None:
        # Verify user exists
        user_result = await db.execute(select(User).where(User.id == handoff_data.assigned_to))
        if not user_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned user not found",
            )
        handoff.assigned_to = handoff_data.assigned_to
    if handoff_data.resolution is not None:
        handoff.resolution = handoff_data.resolution
    if handoff_data.resolution_summary is not None:
        handoff.resolution_summary = handoff_data.resolution_summary
    if handoff_data.tags is not None:
        handoff.tags = handoff_data.tags

    await db.commit()
    await db.refresh(handoff)
    return handoff


@router.post("/{handoff_id}/assign", response_model=HandoffResponse)
async def assign_handoff(
    handoff_id: int,
    user_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Assign handoff ticket to a user."""
    result = await db.execute(
        select(HandoffTicket).where(
            HandoffTicket.id == handoff_id,
            HandoffTicket.chatbot_id == chatbot_id,
        )
    )
    handoff = result.scalar_one_or_none()
    if not handoff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Handoff ticket not found",
        )

    # Verify user exists
    user_result = await db.execute(select(User).where(User.id == user_id))
    if not user_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    handoff.assigned_to = user_id
    handoff.status = HandoffStatus.IN_PROGRESS
    await db.commit()
    await db.refresh(handoff)
    return handoff


@router.post("/{handoff_id}/resolve", response_model=HandoffResponse)
async def resolve_handoff(
    handoff_id: int,
    resolution: str,
    resolution_summary: Optional[str] = None,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Resolve handoff ticket."""
    result = await db.execute(
        select(HandoffTicket).where(
            HandoffTicket.id == handoff_id,
            HandoffTicket.chatbot_id == chatbot_id,
        )
    )
    handoff = result.scalar_one_or_none()
    if not handoff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Handoff ticket not found",
        )

    handoff.status = HandoffStatus.RESOLVED
    handoff.resolution = resolution
    handoff.resolution_summary = resolution_summary
    handoff.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(handoff)
    return handoff