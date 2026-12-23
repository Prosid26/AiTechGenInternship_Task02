"""Analytics tests."""
import pytest
from httpx import AsyncClient
from datetime import datetime, timezone


class TestAnalytics:
    """Test analytics endpoints."""

    async def test_create_analytics_event(self, client: AsyncClient, auth_headers, test_organization, test_chatbot):
        """Test recording an analytics event."""
        response = await client.post(
            f"/api/v1/analytics/organizations/{test_organization.id}/events",
            json={
                "event_type": "chat_started",
                "chatbot_id": test_chatbot.id,
                "session_id": "test-session-123",
                "event_data": {"source": "widget"},
                "latency_ms": 150,
                "tokens_used": 100,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["event_type"] == "chat_started"
        assert data["chatbot_id"] == test_chatbot.id
        assert data["latency_ms"] == 150

    async def test_analytics_summary(self, client: AsyncClient, auth_headers, test_organization, test_chatbot, test_session):
        """Test analytics summary."""
        from app.models.analytics import AnalyticsEvent
        from app.models.enums import AnalyticsEventType

        # Add some events
        events = [
            AnalyticsEvent(
                event_type=AnalyticsEventType.CHAT_STARTED,
                organization_id=test_organization.id,
                chatbot_id=test_chatbot.id,
                latency_ms=100,
                tokens_used=50,
            ),
            AnalyticsEvent(
                event_type=AnalyticsEventType.MESSAGE_SENT,
                organization_id=test_organization.id,
                chatbot_id=test_chatbot.id,
            ),
            AnalyticsEvent(
                event_type=AnalyticsEventType.MESSAGE_RECEIVED,
                organization_id=test_organization.id,
                chatbot_id=test_chatbot.id,
                latency_ms=200,
                tokens_used=75,
            ),
            AnalyticsEvent(
                event_type=AnalyticsEventType.FEEDBACK_SUBMITTED,
                organization_id=test_organization.id,
                chatbot_id=test_chatbot.id,
            ),
        ]
        test_session.add_all(events)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/analytics/organizations/{test_organization.id}/summary",
            params={"days": 30},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_events"] == 4
        assert "chat_started" in data["events_by_type"]
        assert "message_sent" in data["events_by_type"]
        assert data["avg_latency_ms"] == 150  # (100 + 200) / 2
        assert data["total_tokens"] == 125  # 50 + 75

    async def test_chatbot_analytics(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test chatbot-specific analytics."""
        from app.models.analytics import AnalyticsEvent
        from app.models.enums import AnalyticsEventType

        event = AnalyticsEvent(
            event_type=AnalyticsEventType.CHAT_STARTED,
            organization_id=test_chatbot.organization_id,
            chatbot_id=test_chatbot.id,
            latency_ms=100,
        )
        test_session.add(event)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/analytics/chatbots/{test_chatbot.id}/summary",
            params={"days": 30},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_events"] == 1

    async def test_analytics_timeseries(self, client: AsyncClient, auth_headers, test_organization, test_chatbot, test_session):
        """Test analytics time series."""
        from app.models.analytics import AnalyticsEvent
        from app.models.enums import AnalyticsEventType

        event = AnalyticsEvent(
            event_type=AnalyticsEventType.CHAT_STARTED,
            organization_id=test_organization.id,
            chatbot_id=test_chatbot.id,
        )
        test_session.add(event)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/analytics/organizations/{test_organization.id}/timeseries",
            params={"days": 7, "interval": "day"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Should have at least one data point