"""Chatbot tests."""
import pytest
from httpx import AsyncClient


class TestChatbots:
    """Test chatbot endpoints."""

    async def test_create_chatbot(self, client: AsyncClient, auth_headers, test_organization):
        """Test creating a chatbot."""
        response = await client.post(
            "/api/v1/chatbots",
            params={"organization_id": test_organization.id},
            json={
                "name": "My Chatbot",
                "slug": "my-bot",
                "description": "A test chatbot",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "My Chatbot"
        assert data["slug"] == "my-bot"
        assert data["organization_id"] == test_organization.id

    async def test_create_chatbot_duplicate_slug(self, client: AsyncClient, auth_headers, test_organization, test_chatbot):
        """Test creating chatbot with duplicate slug in same org."""
        response = await client.post(
            "/api/v1/chatbots",
            params={"organization_id": test_organization.id},
            json={
                "name": "Another Bot",
                "slug": test_chatbot.slug,
            },
            headers=auth_headers,
        )
        assert response.status_code == 400
        assert "Slug already taken" in response.json()["detail"]

    async def test_list_chatbots(self, client: AsyncClient, auth_headers, test_organization, test_chatbot):
        """Test listing chatbots in organization."""
        response = await client.get(
            "/api/v1/chatbots",
            params={"organization_id": test_organization.id},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(bot["slug"] == test_chatbot.slug for bot in data)

    async def test_get_chatbot(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test getting chatbot by ID."""
        response = await client.get(
            f"/api/v1/chatbots/{test_chatbot.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_chatbot.id
        assert data["name"] == test_chatbot.name

    async def test_update_chatbot(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test updating chatbot."""
        response = await client.patch(
            f"/api/v1/chatbots/{test_chatbot.id}",
            json={
                "name": "Updated Bot Name",
                "system_prompt": "You are a helpful assistant.",
                "retrieval_mode": "hybrid",
                "similarity_threshold": 0.8,
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Bot Name"
        assert data["system_prompt"] == "You are a helpful assistant."

    async def test_create_widget_key(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test creating a widget key."""
        response = await client.post(
            f"/api/v1/chatbots/{test_chatbot.id}/widget-keys",
            json={"name": "Website Widget"},
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Website Widget"
        assert data["public_key"].startswith("cfq_pub_")
        assert data["is_active"] is True

    async def test_list_widget_keys(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test listing widget keys."""
        from app.models.widget_key import WidgetKey
        import secrets

        # Create a widget key
        widget_key = WidgetKey(
            public_key=f"cfq_pub_{secrets.token_urlsafe(16)}",
            secret_key=f"cfq_sec_{secrets.token_urlsafe(32)}",
            name="Test Key",
            chatbot_id=test_chatbot.id,
        )
        test_session.add(widget_key)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/chatbots/{test_chatbot.id}/widget-keys",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_revoke_widget_key(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test revoking a widget key."""
        from app.models.widget_key import WidgetKey
        import secrets

        widget_key = WidgetKey(
            public_key=f"cfq_pub_{secrets.token_urlsafe(16)}",
            secret_key=f"cfq_sec_{secrets.token_urlsafe(32)}",
            name="Key to Revoke",
            chatbot_id=test_chatbot.id,
        )
        test_session.add(widget_key)
        await test_session.commit()
        await test_session.refresh(widget_key)

        response = await client.delete(
            f"/api/v1/chatbots/{test_chatbot.id}/widget-keys/{widget_key.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204