"""Health check tests."""
import pytest
from httpx import AsyncClient


class TestHealth:
    """Test health check endpoints."""

    async def test_health_check(self, client: AsyncClient):
        """Test basic health check."""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "timestamp" in data
        assert data["service"] == "citefaq-api"

    async def test_detailed_health_check(self, client: AsyncClient):
        """Test detailed health check with database."""
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "database" in data
        assert "llm_provider" in data
        assert "features" in data

    async def test_root_endpoint(self, client: AsyncClient):
        """Test root endpoint."""
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "CiteFAQ API"
        assert "docs" in data
        assert "health" in data

    async def test_widget_js_endpoint(self, client: AsyncClient):
        """Test widget JavaScript endpoint."""
        response = await client.get("/widget/citefaq-widget.js")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/javascript"
        # Should return fallback if not built
        assert "CiteFAQ" in response.text