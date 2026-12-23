"""FAQs API routes."""
from typing import  List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_chatbot, get_chatbot_editor
from app.services.faq_service import FAQService
from app.models.faq import FAQ
from app.models.chatbot import Chatbot
from app.models.user import User
from app.models.enums import ContentStatus


router = APIRouter(prefix="/faqs", tags=["faqs"])


# Schemas
class FAQCreate(BaseModel):
    question: str
    answer: str
    category: Optional[str] = None
    tags: Optional[str] = None
    priority: int = 0


class FAQUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    priority: Optional[int] = None
    status: Optional[ContentStatus] = None


class FAQResponse(BaseModel):
    id: int
    question: str
    answer: str
    category: Optional[str]
    tags: Optional[str]
    priority: int
    status: ContentStatus
    version: int
    chatbot_id: int
    created_at: str
    updated_at: str
    published_at: Optional[str]
    source_type: Optional[str]
    source_id: Optional[str]

    class Config:
        from_attributes = True


class FAQListResponse(BaseModel):
    items: List[FAQResponse]
    total: int
    skip: int
    limit: int


@router.post("/chatbots/{chatbot_id}", response_model=FAQResponse, status_code=status.HTTP_201_CREATED)
async def create_faq(
    chatbot_id: int,
    faq_data: FAQCreate,
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new FAQ (editor+)."""
    service = FAQService(db)
    faq = await service.create_faq(
        chatbot_id=chatbot_id,
        question=faq_data.question,
        answer=faq_data.answer,
        category=faq_data.category,
        tags=faq_data.tags,
        priority=faq_data.priority,
        user_id=current_user.id,
    )
    return faq


@router.get("/chatbots/{chatbot_id}", response_model=FAQListResponse)
async def list_faqs(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    status: Optional[ContentStatus] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List FAQs for a chatbot."""
    service = FAQService(db)
    faqs = await service.list_faqs(
        chatbot_id=chatbot_id,
        status=status,
        category=category,
        search=search,
        skip=skip,
        limit=limit,
    )
    total = await service.count_faqs(chatbot_id, status)
    return FAQListResponse(items=faqs, total=total, skip=skip, limit=limit)


@router.get("/chatbots/{chatbot_id}/categories", response_model=List[str])
async def get_categories(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    db: AsyncSession = Depends(get_db),
):
    """Get all categories for a chatbot."""
    service = FAQService(db)
    return await service.get_categories(chatbot_id)


@router.get("/{faq_id}", response_model=FAQResponse)
async def get_faq(
    faq_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot),
    db: AsyncSession = Depends(get_db),
):
    """Get FAQ by ID."""
    service = FAQService(db)
    faq = await service.get_faq(faq_id, chatbot_id)
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )
    return faq


@router.patch("/{faq_id}", response_model=FAQResponse)
async def update_faq(
    faq_id: int,
    faq_data: FAQUpdate,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update FAQ (editor+)."""
    service = FAQService(db)
    faq = await service.update_faq(
        faq_id=faq_id,
        chatbot_id=chatbot_id,
        question=faq_data.question,
        answer=faq_data.answer,
        category=faq_data.category,
        tags=faq_data.tags,
        priority=faq_data.priority,
        status=faq_data.status,
        user_id=current_user.id if faq_data.status == ContentStatus.PUBLISHED else None,
    )
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )
    return faq


@router.delete("/{faq_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_faq(
    faq_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Delete FAQ (editor+)."""
    service = FAQService(db)
    success = await service.delete_faq(faq_id, chatbot_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )


@router.post("/{faq_id}/publish", response_model=FAQResponse)
async def publish_faq(
    faq_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Publish an FAQ (approve from pending_review)."""
    service = FAQService(db)
    faq = await service.publish_faq(faq_id, chatbot_id, current_user.id)
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )
    return faq


@router.post("/{faq_id}/archive", response_model=FAQResponse)
async def archive_faq(
    faq_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Archive an FAQ."""
    service = FAQService(db)
    faq = await service.archive_faq(faq_id, chatbot_id)
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )
    return faq


@router.post("/{faq_id}/reject", response_model=FAQResponse)
async def reject_faq(
    faq_id: int,
    chatbot_id: int = Query(..., description="Chatbot ID"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    db: AsyncSession = Depends(get_db),
):
    """Reject an FAQ."""
    service = FAQService(db)
    faq = await service.reject_faq(faq_id, chatbot_id)
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found",
        )
    return faq