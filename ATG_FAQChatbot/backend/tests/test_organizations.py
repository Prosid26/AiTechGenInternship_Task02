"""Organization tests."""
import pytest
from httpx import AsyncClient


class TestOrganizations:
    """Test organization endpoints."""

    async def test_create_organization(self, client: AsyncClient, auth_headers):
        """Test creating an organization."""
        response = await client.post(
            "/api/v1/organizations",
            json={
                "name": "My Organization",
                "slug": "my-org",
                "description": "My test organization",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "My Organization"
        assert data["slug"] == "my-org"
        assert data["owner_id"] is not None

    async def test_create_organization_duplicate_slug(self, client: AsyncClient, auth_headers, test_organization):
        """Test creating organization with duplicate slug."""
        response = await client.post(
            "/api/v1/organizations",
            json={
                "name": "Another Org",
                "slug": test_organization.slug,
            },
            headers=auth_headers,
        )
        assert response.status_code == 400
        assert "Slug already taken" in response.json()["detail"]

    async def test_list_organizations(self, client: AsyncClient, auth_headers, test_organization):
        """Test listing user's organizations."""
        response = await client.get(
            "/api/v1/organizations",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(org["slug"] == test_organization.slug for org in data)

    async def test_get_organization(self, client: AsyncClient, auth_headers, test_organization):
        """Test getting organization by ID."""
        response = await client.get(
            f"/api/v1/organizations/{test_organization.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_organization.id
        assert data["name"] == test_organization.name

    async def test_update_organization(self, client: AsyncClient, auth_headers, test_organization):
        """Test updating organization."""
        response = await client.patch(
            f"/api/v1/organizations/{test_organization.id}",
            json={
                "name": "Updated Name",
                "description": "Updated description",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"

    async def test_list_members(self, client: AsyncClient, auth_headers, test_organization, test_user):
        """Test listing organization members."""
        response = await client.get(
            f"/api/v1/organizations/{test_organization.id}/members",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(m["user_id"] == test_user.id for m in data)

    async def test_add_member(self, client: AsyncClient, auth_headers, test_organization, test_session):
        """Test adding a member to organization."""
        # Create another user
        from app.models.user import User
        from app.core.security import get_password_hash

        other_user = User(
            email="other@example.com",
            hashed_password=get_password_hash("password"),
            full_name="Other User",
        )
        test_session.add(other_user)
        await test_session.commit()
        await test_session.refresh(other_user)

        response = await client.post(
            f"/api/v1/organizations/{test_organization.id}/members",
            json={
                "user_id": other_user.id,
                "role": "editor",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["user_id"] == other_user.id
        assert data["role"] == "editor"

    async def test_update_member_role(self, client: AsyncClient, auth_headers, test_organization, test_user, test_session):
        """Test updating member role."""
        response = await client.patch(
            f"/api/v1/organizations/{test_organization.id}/members/{test_user.id}",
            json={"role": "admin"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "admin"

    async def test_remove_member(self, client: AsyncClient, auth_headers, test_organization, test_user, test_session):
        """Test removing a member."""
        # Create another user to remove
        from app.models.user import User
        from app.core.security import get_password_hash

        other_user = User(
            email="toremove@example.com",
            hashed_password=get_password_hash("password"),
        )
        test_session.add(other_user)
        await test_session.commit()
        await test_session.refresh(other_user)

        # Add as member first
        from app.models.organization_member import OrganizationMember
        from app.models.enums import UserRole

        member = OrganizationMember(
            organization_id=test_organization.id,
            user_id=other_user.id,
            role=UserRole.VIEWER,
        )
        test_session.add(member)
        await test_session.commit()

        # Remove
        response = await client.delete(
            f"/api/v1/organizations/{test_organization.id}/members/{other_user.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204