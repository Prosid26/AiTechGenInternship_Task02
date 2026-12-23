"""Authentication tests."""
import pytest
from httpx import AsyncClient


class TestAuth:
    """Test authentication endpoints."""

    async def test_register(self, client: AsyncClient):
        """Test user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "securepassword123",
                "full_name": "New User",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data

    async def test_register_duplicate_email(self, client: AsyncClient, test_user):
        """Test registration with duplicate email."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "password123",
            },
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    async def test_login(self, client: AsyncClient, test_user):
        """Test user login."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

        # Check cookies are set
        assert "cfq_access_token" in response.cookies
        assert "cfq_refresh_token" in response.cookies

    async def test_login_wrong_password(self, client: AsyncClient, test_user):
        """Test login with wrong password."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with nonexistent user."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 401

    async def test_get_me(self, client: AsyncClient, auth_headers):
        """Test getting current user info."""
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"

    async def test_get_me_unauthorized(self, client: AsyncClient):
        """Test getting current user without auth."""
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_logout(self, client: AsyncClient, auth_headers):
        """Test logout."""
        response = await client.post(
            "/api/v1/auth/logout",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert "Logged out" in response.json()["message"]

    async def test_refresh_token(self, client: AsyncClient, test_user):
        """Test token refresh."""
        # First login to get refresh token
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword",
            },
        )
        refresh_token = login_response.cookies.get("cfq_refresh_token")
        assert refresh_token

        # Refresh
        response = await client.post(
            "/api/v1/auth/refresh",
            cookies={"cfq_refresh_token": refresh_token},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

    async def test_password_reset_request(self, client: AsyncClient, test_user):
        """Test password reset request."""
        response = await client.post(
            "/api/v1/auth/password-reset/request",
            json={"email": test_user.email},
        )
        assert response.status_code == 200
        # In dev mode, token should be returned
        data = response.json()
        assert "message" in data

    async def test_password_reset_confirm(self, client: AsyncClient, test_user, test_session):
        """Test password reset confirmation."""
        from app.core.auth import create_password_reset_token_db

        # Create a reset token
        token, _ = await create_password_reset_token_db(test_user, test_session)

        response = await client.post(
            "/api/v1/auth/password-reset/confirm",
            json={
                "token": token,
                "new_password": "newpassword123",
            },
        )
        assert response.status_code == 200
        assert "Password reset successful" in response.json()["message"]

    async def test_admin_login(self, client: AsyncClient):
        """Test admin key login (dev only)."""
        # This requires ENABLE_LEGACY_ADMIN_KEY=true and ADMIN_KEY set
        # Skip if not configured
        pass