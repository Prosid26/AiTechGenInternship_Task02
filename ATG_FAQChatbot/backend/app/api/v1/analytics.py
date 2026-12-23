"""Analytics API routes."""
from typing import  List, Optional
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_organization_admin, get_chatbot
from app.models.analytics import AnalyticsEvent
from app.models.organization import Organization
from app.models.chatbot import Chatbot
from app.models.user import User
from app.models.enums import AnalyticsEventType


router = APIRouter(prefix="/analytics", tags=["analytics"])


# Schemas
class AnalyticsEventCreate(BaseModel):
    event_type: AnalyticsEventType
    chatbot_id: Optional[int] = None
    session_id: Optional[str] = None
    event_data: Optional[dict] = None
    latency_ms: Optional[int] = None
    tokens_used: Optional[int] = None
    cost_usd: Optional[float] = None


class AnalyticsEventResponse(BaseModel):
    id: int
    event_type: AnalyticsEventType
    organization_id: int
    chatbot_id: Optional[int]
    user_id: Optional[int]
    session_id: Optional[str]
    created_at: datetime
    event_data: Optional[dict]
    latency_ms: Optional[int]
    tokens_used: Optional[int]
    cost_usd: Optional[float]

    class Config:
        from_attributes = True


class AnalyticsSummary(BaseModel):
    total_events: int
    events_by_type: dict
    events_by_chatbot: dict
    avg_latency_ms: Optional[float]
    total_tokens: int
    total_cost_usd: float
    period_start: str
    period_end: str


class TimeSeriesPoint(BaseModel):
    timestamp: str
    count: int


@router.post("/organizations/{organization_id}/events", response_model=AnalyticsEventResponse, status_code=status.HTTP_201_CREATED)
async def create_analytics_event(
    organization_id: int,
    event_data: AnalyticsEventCreate,
    org: Organization = Depends(get_organization_admin),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Record an analytics event."""
    # Verify chatbot belongs to organization
    if event_data.chatbot_id:
        result = await db.execute(
            select(Chatbot).where(
                Chatbot.id == event_data.chatbot_id,
                Chatbot.organization_id == organization_id,
            )
        )
        chatbot = result.scalar_one_or_none()
        if not chatbot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chatbot not found in this organization",
            )

    event = AnalyticsEvent(
        event_type=event_data.event_type,
        organization_id=organization_id,
        chatbot_id=event_data.chatbot_id,
        user_id=current_user.id,
        session_id=event_data.session_id,
        event_data=event_data.event_data,
        latency_ms=event_data.latency_ms,
        tokens_used=event_data.tokens_used,
        cost_usd=event_data.cost_usd,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


@router.get("/organizations/{org_id}/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    chatbot_id: Optional[int] = Query(None),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get analytics summary for an organization."""
    period_end = datetime.now(timezone.utc)
    period_start = period_end - timedelta(days=days)

    # Base query
    base_query = select(AnalyticsEvent).where(
        AnalyticsEvent.organization_id == org_id,
        AnalyticsEvent.created_at >= period_start,
        AnalyticsEvent.created_at <= period_end,
    )
    if chatbot_id:
        base_query = base_query.where(AnalyticsEvent.chatbot_id == chatbot_id)

    # Total events
    total_result = await db.execute(
        select(func.count(AnalyticsEvent.id)).select_from(base_query.subquery())
    )
    total_events = total_result.scalar() or 0

    # Events by type
    type_result = await db.execute(
        select(AnalyticsEvent.event_type, func.count(AnalyticsEvent.id))
        .select_from(base_query.subquery())
        .group_by(AnalyticsEvent.event_type)
    )
    events_by_type = {row[0].value: row[1] for row in type_result.all()}

    # Events by chatbot
    chatbot_result = await db.execute(
        select(AnalyticsEvent.chatbot_id, func.count(AnalyticsEvent.id))
        .select_from(base_query.subquery())
        .group_by(AnalyticsEvent.chatbot_id)
    )
    events_by_chatbot = {str(row[0] or "unknown"): row[1] for row in chatbot_result.all()}

    # Average latency
    latency_result = await db.execute(
        select(func.avg(AnalyticsEvent.latency_ms))
        .select_from(base_query.subquery())
        .where(AnalyticsEvent.latency_ms.is_not(None))
    )
    avg_latency = latency_result.scalar()

    # Total tokens
    tokens_result = await db.execute(
        select(func.sum(AnalyticsEvent.tokens_used))
        .select_from(base_query.subquery())
        .where(AnalyticsEvent.tokens_used.is_not(None))
    )
    total_tokens = tokens_result.scalar() or 0

    # Total cost
    cost_result = await db.execute(
        select(func.sum(AnalyticsEvent.cost_usd))
        .select_from(base_query.subquery())
        .where(AnalyticsEvent.cost_usd.is_not(None))
    )
    total_cost = cost_result.scalar() or 0.0

    return AnalyticsSummary(
        total_events=total_events,
        events_by_type=events_by_type,
        events_by_chatbot=events_by_chatbot,
        avg_latency_ms=avg_latency,
        total_tokens=total_tokens,
        total_cost_usd=total_cost,
        period_start=period_start.isoformat(),
        period_end=period_end.isoformat(),
    )


@router.get("/organizations/{org_id}/timeseries", response_model=List[TimeSeriesPoint])
async def get_analytics_timeseries(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    event_type: Optional[AnalyticsEventType] = Query(None),
    chatbot_id: Optional[int] = Query(None),
    days: int = Query(30, ge=1, le=365),
    interval: str = Query("day", pattern="^(hour|day|week)$"),
    db: AsyncSession = Depends(get_db),
):
    """Get time series data for analytics."""
    period_end = datetime.now(timezone.utc)
    period_start = period_end - timedelta(days=days)

    # Build date truncation based on interval
    if interval == "hour":
        date_trunc = "date_trunc('hour', created_at)"
    elif interval == "day":
        date_trunc = "date_trunc('day', created_at)"
    else:  # week
        date_trunc = "date_trunc('week', created_at)"

    query = f"""
        SELECT {date_trunc} as period, COUNT(*) as count
        FROM analytics_events
        WHERE organization_id = :org_id
          AND created_at >= :period_start
          AND created_at <= :period_end
    """
    params = {
        "org_id": org_id,
        "period_start": period_start,
        "period_end": period_end,
    }

    if event_type:
        query += " AND event_type = :event_type"
        params["event_type"] = event_type.value

    if chatbot_id:
        query += " AND chatbot_id = :chatbot_id"
        params["chatbot_id"] = chatbot_id

    query += f" GROUP BY {date_trunc} ORDER BY period"

    result = await db.execute(text(query), params)
    return [
        TimeSeriesPoint(timestamp=row[0].isoformat(), count=row[1])
        for row in result.all()
    ]


@router.get("/chatbots/{chatbot_id}/summary", response_model=AnalyticsSummary)
async def get_chatbot_analytics(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get analytics summary for a specific chatbot."""
    org = await get_organization_admin(chatbot.organization_id, chatbot, db)  # Reuse for org access
    return await get_analytics_summary(chatbot.organization_id, org, chatbot_id, days, db)