"""Webhooks management routes."""
from typing import  List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_organization_admin
from app.core.security import generate_secret_key
from app.models.webhook import Webhook, WebhookDelivery
from app.models.organization import Organization
from app.models.user import User
from app.models.enums import AnalyticsEventType


router = APIRouter(prefix="/webhooks", tags=["webhooks"])


# Schemas
class WebhookCreate(BaseModel):
    name: str
    url: str
    events: List[str] = []  # Event types to subscribe to
    chatbot_ids: Optional[List[int]] = None
    max_retries: int = 3
    retry_delay_seconds: int = 60


class WebhookUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    events: Optional[List[str]] = None
    chatbot_ids: Optional[List[int]] = None
    is_active: Optional[bool] = None
    max_retries: Optional[int] = None
    retry_delay_seconds: Optional[int] = None


class WebhookResponse(BaseModel):
    id: int
    name: str
    url: str
    events: List[str]
    is_active: bool
    organization_id: int
    created_at: str
    updated_at: str
    last_triggered_at: Optional[str]
    last_success_at: Optional[str]
    last_failure_at: Optional[str]
    failure_count: int
    max_retries: int
    retry_delay_seconds: int
    chatbot_ids: Optional[List[int]]

    class Config:
        from_attributes = True


class WebhookCreateResponse(BaseModel):
    secret: str  # Only returned once!
    webhook: WebhookResponse


class WebhookDeliveryResponse(BaseModel):
    id: int
    webhook_id: int
    event_type: str
    status_code: Optional[int]
    success: bool
    attempt: int
    created_at: str
    completed_at: Optional[str]

    class Config:
        from_attributes = True


@router.post("/organizations/{org_id}", response_model=WebhookCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_webhook(
    org_id: int,
    webhook_data: WebhookCreate,
    org: Organization = Depends(get_organization_admin),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new webhook (admin only)."""
    # Validate events
    valid_events = [e.value for e in AnalyticsEventType]
    for event in webhook_data.events:
        if event not in valid_events:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid event type: {event}. Valid: {valid_events}",
            )

    # Verify chatbots belong to organization
    if webhook_data.chatbot_ids:
        from app.models.chatbot import Chatbot
        result = await db.execute(
            select(Chatbot).where(
                Chatbot.id.in_(webhook_data.chatbot_ids),
                Chatbot.organization_id == org_id,
            )
        )
        chatbots = list(result.scalars().all())
        if len(chatbots) != len(webhook_data.chatbot_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more chatbots not found in this organization",
            )

    # Generate secret
    secret = generate_secret_key()

    webhook = Webhook(
        name=webhook_data.name,
        url=webhook_data.url,
        secret=secret,
        events=webhook_data.events,
        organization_id=org_id,
        created_by=current_user.id,
        chatbot_ids=webhook_data.chatbot_ids,
        max_retries=webhook_data.max_retries,
        retry_delay_seconds=webhook_data.retry_delay_seconds,
    )
    db.add(webhook)
    await db.commit()
    await db.refresh(webhook)

    return WebhookCreateResponse(
        secret=secret,  # Only returned once!
        webhook=WebhookResponse.from_orm(webhook),
    )


@router.get("/organizations/{org_id}", response_model=List[WebhookResponse])
async def list_webhooks(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db),
):
    """List webhooks for an organization."""
    stmt = select(Webhook).where(Webhook.organization_id == org_id)
    if active_only:
        stmt = stmt.where(Webhook.is_active == True)
    stmt = stmt.order_by(Webhook.created_at.desc())

    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/organizations/{org_id}/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    org_id: int,
    webhook_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get webhook details."""
    result = await db.execute(
        select(Webhook).where(
            Webhook.id == webhook_id,
            Webhook.organization_id == org_id,
        )
    )
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found",
        )
    return webhook


@router.patch("/organizations/{org_id}/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    org_id: int,
    webhook_id: int,
    webhook_data: WebhookUpdate,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update webhook settings."""
    result = await db.execute(
        select(Webhook).where(
            Webhook.id == webhook_id,
            Webhook.organization_id == org_id,
        )
    )
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found",
        )

    if webhook_data.name is not None:
        webhook.name = webhook_data.name
    if webhook_data.url is not None:
        webhook.url = webhook_data.url
    if webhook_data.events is not None:
        # Validate events
        valid_events = [e.value for e in AnalyticsEventType]
        for event in webhook_data.events:
            if event not in valid_events:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid event type: {event}",
                )
        webhook.events = webhook_data.events
    if webhook_data.chatbot_ids is not None:
        # Verify chatbots
        if webhook_data.chatbot_ids:
            from app.models.chatbot import Chatbot
            result = await db.execute(
                select(Chatbot).where(
                    Chatbot.id.in_(webhook_data.chatbot_ids),
                    Chatbot.organization_id == org_id,
                )
            )
            chatbots = list(result.scalars().all())
            if len(chatbots) != len(webhook_data.chatbot_ids):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="One or more chatbots not found in this organization",
                )
        webhook.chatbot_ids = webhook_data.chatbot_ids
    if webhook_data.is_active is not None:
        webhook.is_active = webhook_data.is_active
    if webhook_data.max_retries is not None:
        webhook.max_retries = webhook_data.max_retries
    if webhook_data.retry_delay_seconds is not None:
        webhook.retry_delay_seconds = webhook_data.retry_delay_seconds

    await db.commit()
    await db.refresh(webhook)
    return webhook


@router.post("/organizations/{org_id}/{webhook_id}/test")
async def test_webhook(
    org_id: int,
    webhook_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Send a test webhook payload."""
    result = await db.execute(
        select(Webhook).where(
            Webhook.id == webhook_id,
            Webhook.organization_id == org_id,
        )
    )
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found",
        )

    # Send test payload
    import hmac
    import hashlib
    import json
    import httpx

    test_payload = {
        "event": "webhook.test",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": {"message": "This is a test webhook from CiteFAQ"},
    }

    payload_bytes = json.dumps(test_payload).encode()
    signature = hmac.new(
        webhook.secret.encode(),
        payload_bytes,
        hashlib.sha256,
    ).hexdigest()

    async with httpx.AsyncClient(timeout=10) as client:
        try:
            response = await client.post(
                webhook.url,
                content=payload_bytes,
                headers={
                    "Content-Type": "application/json",
                    "X-CiteFAQ-Signature": f"sha256={signature}",
                    "X-CiteFAQ-Event": "webhook.test",
                },
            )
            success = response.status_code < 400
            return {
                "success": success,
                "status_code": response.status_code,
                "response": response.text[:500] if not success else None,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }


@router.get("/organizations/{org_id}/{webhook_id}/deliveries", response_model=List[WebhookDeliveryResponse])
async def list_webhook_deliveries(
    org_id: int,
    webhook_id: int,
    org: Organization = Depends(get_organization_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List webhook delivery attempts."""
    result = await db.execute(
        select(WebhookDelivery)
        .where(WebhookDelivery.webhook_id == webhook_id)
        .order_by(WebhookDelivery.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


@router.delete("/organizations/{org_id}/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook(
    org_id: int,
    webhook_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete a webhook."""
    result = await db.execute(
        select(Webhook).where(
            Webhook.id == webhook_id,
            Webhook.organization_id == org_id,
        )
    )
    webhook = result.scalar_one_or_none()
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found",
        )

    await db.delete(webhook)
    await db.commit()