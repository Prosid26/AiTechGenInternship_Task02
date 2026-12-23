"""Webhooks tests."""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch


class TestWebhooks:
    """Test webhook endpoints."""

    async def test_create_webhook(self, client: AsyncClient, auth_headers, test_organization):
        """Test creating a webhook."""
        response = await client.post(
            f"/api/v1/webhooks/organizations/{test_organization.id}",
            json={
                "name": "Test Webhook",
                "url": "https://example.com/webhook",
                "events": ["chat_started", "feedback_submitted"],
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert "secret" in data  # Secret returned once
        assert data["webhook"]["name"] == "Test Webhook"
        assert data["webhook"]["url"] == "https://example.com/webhook"
        assert "chat_started" in data["webhook"]["events"]

    async def test_list_webhooks(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test listing webhooks."""
        from app.models.webhook import Webhook
        from app.core.security import generate_secret_key

        secret = generate_secret_key()
        webhook = Webhook(
            name="Existing Webhook",
            url="https://example.com/webhook",
            secret=secret,
            events=["chat_started"],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(webhook)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/webhooks/organizations/{test_organization.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_get_webhook(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test getting webhook details."""
        from app.models.webhook import Webhook
        from app.core.security import generate_secret_key

        secret = generate_secret_key()
        webhook = Webhook(
            name="Webhook to Get",
            url="https://example.com/webhook",
            secret=secret,
            events=["feedback_submitted"],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(webhook)
        await test_session.commit()
        await test_session.refresh(webhook)

        response = await client.get(
            f"/api/v1/webhooks/organizations/{test_organization.id}/{webhook.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == webhook.id
        assert data["name"] == "Webhook to Get"
        # Secret should NOT be returned
        assert "secret" not in data

    async def test_update_webhook(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test updating webhook."""
        from app.models.webhook import Webhook
        from app.core.security import generate_secret_key

        secret = generate_secret_key()
        webhook = Webhook(
            name="Webhook to Update",
            url="https://example.com/webhook",
            secret=secret,
            events=["chat_started"],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(webhook)
        await test_session.commit()
        await test_session.refresh(webhook)

        response = await client.patch(
            f"/api/v1/webhooks/organizations/{test_organization.id}/{webhook.id}",
            json={
                "name": "Updated Webhook",
                "events": ["chat_started", "feedback_submitted", "handoff_requested"],
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Webhook"
        assert "handoff_requested" in data["events"]

    async def test_test_webhook(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test sending test webhook."""
        from app.models.webhook import Webhook
        from app.core.security import generate_secret_key

        secret = generate_secret_key()
        webhook = Webhook(
            name="Test Webhook",
            url="https://httpbin.org/post",  # Use a test endpoint
            secret=secret,
            events=["chat_started"],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(webhook)
        await test_session.commit()
        await test_session.refresh(webhook)

        # This would actually send a request - skip in unit tests
        # response = await client.post(...)

    async def test_list_deliveries(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test listing webhook deliveries."""
        from app.models.webhook import Webhook, WebhookDelivery
        from app.core.security import generate_secret_key

        secret = generate_secret_key()
        webhook = Webhook(
            name="Webhook with Deliveries",
            url="https://example.com/webhook",
            secret=secret,
            events=["chat_started"],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(webhook)
        await test_session.flush()

        delivery = WebhookDelivery(
            webhook_id=webhook.id,
            event_type="chat_started",
            payload={"test": "data"},
            status_code=200,
            success=True,
            attempt=1,
        )
        test_session.add(delivery)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/webhooks/organizations/{test_organization.id}/{webhook.id}/deliveries",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["event_type"] == "chat_started"
        assert data[0]["success"] is True