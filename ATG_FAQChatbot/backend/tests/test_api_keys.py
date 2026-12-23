"""API Keys tests."""
import pytest
from httpx import AsyncClient


class TestAPIKeys:
    """Test API key endpoints."""

    async def test_create_api_key(self, client: AsyncClient, auth_headers, test_organization, test_chatbot):
        """Test creating an API key."""
        response = await client.post(
            f"/api/v1/api-keys/organizations/{test_organization.id}",
            json={
                "name": "Test API Key",
                "scopes": ["read", "chat"],
                "chatbot_id": test_chatbot.id,
                "expires_in_days": 30,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert "api_key" in data  # Full key returned once
        assert data["key_info"]["name"] == "Test API Key"
        assert "chat" in data["key_info"]["scopes"]
        assert data["key_info"]["chatbot_id"] == test_chatbot.id

    async def test_list_api_keys(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test listing API keys."""
        from app.models.api_key import APIKey
        from app.core.security import generate_api_key, hash_token
        from app.models.enums import APIKeyScope

        raw_key = generate_api_key()
        key_hash = hash_token(raw_key)

        api_key = APIKey(
            name="Existing Key",
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            scopes=[APIKeyScope.READ],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(api_key)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/api-keys/organizations/{test_organization.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_get_api_key(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test getting API key details (without the actual key)."""
        from app.models.api_key import APIKey
        from app.core.security import generate_api_key, hash_token

        raw_key = generate_api_key()
        key_hash = hash_token(raw_key)

        api_key = APIKey(
            name="Key to Get",
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            scopes=[APIKeyScope.READ],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(api_key)
        await test_session.commit()
        await test_session.refresh(api_key)

        response = await client.get(
            f"/api/v1/api-keys/organizations/{test_organization.id}/{api_key.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == api_key.id
        assert data["name"] == "Key to Get"
        # Full key should NOT be returned
        assert "api_key" not in data

    async def test_revoke_api_key(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test revoking an API key."""
        from app.models.api_key import APIKey
        from app.core.security import generate_api_key, hash_token

        raw_key = generate_api_key()
        key_hash = hash_token(raw_key)

        api_key = APIKey(
            name="Key to Revoke",
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            scopes=[APIKeyScope.READ],
            organization_id=test_organization.id,
            created_by=1,
        )
        test_session.add(api_key)
        await test_session.commit()
        await test_session.refresh(api_key)

        response = await client.post(
            f"/api/v1/api-keys/organizations/{test_organization.id}/{api_key.id}/revoke",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False
        assert data["revoked_at"] is not None

    async def test_api_key_authentication(self, client: AsyncClient, test_organization, test_chatbot, test_session):
        """Test API key authentication for chat."""
        from app.models.api_key import APIKey
        from app.core.security import generate_api_key, hash_token
        from app.models.enums import APIKeyScope

        raw_key = generate_api_key()
        key_hash = hash_token(raw_key)

        api_key = APIKey(
            name="Chat API Key",
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            scopes=[APIKeyScope.CHAT, APIKeyScope.READ],
            organization_id=test_organization.id,
            chatbot_id=test_chatbot.id,
            created_by=1,
        )
        test_session.add(api_key)
        await test_session.commit()

        # Use API key for chat
        from app.models.faq import FAQ
        from app.models.enums import ContentStatus

        faq = FAQ(
            question="API Key Test",
            answer="This works with API key.",
            status=ContentStatus.PUBLISHED,
            chatbot_id=test_chatbot.id,
        )
        test_session.add(faq)
        await test_session.commit()

        response = await client.post(
            f"/api/v1/chat/api/chatbots/{test_chatbot.id}/message",
            json={"message": "API Key Test"},
            headers={"X-API-Key": raw_key},
        )
        assert response.status_code == 200
        data = response.json()
        assert "content" in data