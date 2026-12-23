"""Feedback API routes."""
from typing import  List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_chatbot, get_widget_key
from app.models.feedback import Feedback
from app.models.chatbot import Chatbot
from app.models.widget_key import WidgetKey
from app.models.enums import FeedbackType
from app.models.user import User


router = APIRouter(prefix="/feedback", tags=["feedback"])


# Schemas
class FeedbackCreate(BaseModel):
    feedback_type: FeedbackType
    comment: Optional[str] = None
    message_id: Optional[int] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    citations: Optional[List[dict]] = None


class FeedbackResponse(BaseModel):
    id: int
    feedback_type: FeedbackType
    comment: Optional[str]
    chatbot_id: int
    message_id: Optional[int]
    session_id: Optional[str]
    created_at: str
    question: Optional[str]
    answer: Optional[str]

    class Config:
        from_attributes = True


class FeedbackSummary(BaseModel):
    total: int
    helpful: int
    not_helpful: int
    incorrect: int
    outdated: int
    helpful_rate: float


@router.post("/chatbots/{chatbot_id}", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    chatbot_id: int,
    feedback_data: FeedbackCreate,
    request: Request,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: Optional[User] = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit feedback (authenticated user)."""
    # Get client info
    forwarded = request.headers.get("X-Forwarded-For")
    ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
    import hashlib
    ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:16]
    user_agent = request.headers.get("User-Agent")

    feedback = Feedback(
        feedback_type=feedback_data.feedback_type,
        comment=feedback_data.comment,
        chatbot_id=chatbot_id,
        message_id=feedback_data.message_id,
        user_id=current_user.id if current_user else None,
        question=feedback_data.question,
        answer=feedback_data.answer,
        citations=feedback_data.citations,
        user_agent=user_agent,
        ip_hash=ip_hash,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return feedback


@router.post("/widget/chatbots/{chatbot_id}", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def widget_submit_feedback(
    chatbot_id: int,
    feedback_data: FeedbackCreate,
    request: Request,
    widget_key: WidgetKey = Depends(get_widget_key),
    db: AsyncSession = Depends(get_db),
):
    """Submit feedback from widget (public)."""
    if widget_key.chatbot_id != chatbot_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Widget key not valid for this chatbot",
        )

    # Get client info
    forwarded = request.headers.get("X-Forwarded-For")
    ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
    import hashlib
    ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:16]
    user_agent = request.headers.get("User-Agent")

    feedback = Feedback(
        feedback_type=feedback_data.feedback_type,
        comment=feedback_data.comment,
        chatbot_id=chatbot_id,
        message_id=feedback_data.message_id,
        session_id=feedback_data.message_id,  # Use message_id as session_id for widget
        question=feedback_data.question,
        answer=feedback_data.answer,
        citations=feedback_data.citations,
        user_agent=user_agent,
        ip_hash=ip_hash,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return feedback


@router.get("/chatbots/{chatbot_id}", response_model=List[FeedbackResponse])
async def list_feedback(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    feedback_type: Optional[FeedbackType] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List feedback for a chatbot."""
    stmt = select(Feedback).where(Feedback.chatbot_id == chatbot_id)
    if feedback_type:
        stmt = stmt.where(Feedback.feedback_type == feedback_type)
    stmt = stmt.order_by(Feedback.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/chatbots/{chatbot_id}/summary", response_model=FeedbackSummary)
async def get_feedback_summary(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get feedback summary for a chatbot."""
    period_start = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(Feedback.feedback_type, func.count(Feedback.id))
        .where(
            Feedback.chatbot_id == chatbot_id,
            Feedback.created_at >= period_start,
        )
        .group_by(Feedback.feedback_type)
    )
    counts = {row[0].value: row[1] for row in result.all()}

    total = sum(counts.values())
    helpful = counts.get("helpful", 0)
    not_helpful = counts.get("not_helpful", 0)
    incorrect = counts.get("incorrect", 0)
    outdated = counts.get("outdated", 0)

    return FeedbackSummary(
        total=total,
        helpful=helpful,
        not_helpful=not_helpful,
        incorrect=incorrect,
        outdated=outdated,
        helpful_rate=helpful / total if total > 0 else 0.0,
    )