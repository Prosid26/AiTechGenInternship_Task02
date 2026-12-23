"""Workspace tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_workspace(client: AsyncClient, auth_headers):
    """Test creating a workspace."""
    response = await client.post(
        "/api/v1/workspaces",
        json={"name": "My Workspace", "slug": "my-workspace"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "My Workspace"
    assert data["slug"] == "my-workspace"
    assert data["owner_id"] == 1


@pytest.mark.asyncio
async def test_create_workspace_duplicate_slug(client: AsyncClient, auth_headers, test_workspace):
    """Test creating workspace with duplicate slug."""
    response = await client.post(
        "/api/v1/workspaces",
        json={"name": "Another Workspace", "slug": test_workspace.slug},
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


@pytest.mark.asyncio
async def test_list_workspaces(client: AsyncClient, auth_headers, test_workspace):
    """Test listing workspaces."""
    response = await client.get("/api/v1/workspaces", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert any(w["slug"] == test_workspace.slug for w in data)


@pytest.mark.asyncio
async def test_get_workspace(client: AsyncClient, auth_headers, test_workspace):
    """Test getting a workspace."""
    response = await client.get(
        f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_workspace.id
    assert data["name"] == test_workspace.name
    assert "faq_count" in data


@pytest.mark.asyncio
async def test_get_workspace_not_found(client: AsyncClient, auth_headers):
    """Test getting non-existent workspace."""
    response = await client.get("/api/v1/workspaces/99999", headers=auth_headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_workspace(client: AsyncClient, auth_headers, test_workspace):
    """Test updating a workspace."""
    response = await client.patch(
        f"/api/v1/workspaces/{test_workspace.id}",
        json={"name": "Updated Name", "description": "Updated description"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated description"


@pytest.mark.asyncio
async def test_update_workspace_widget_settings(client: AsyncClient, auth_headers, test_workspace):
    """Test updating widget settings."""
    response = await client.patch(
        f"/api/v1/workspaces/{test_workspace.id}",
        json={
            "widget_primary_color": "#FF0000",
            "widget_position": "bottom-left",
            "widget_theme": "dark",
            "widget_title": "Custom Title",
            "widget_welcome_message": "Welcome!",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["widget_primary_color"] == "#FF0000"
    assert data["widget_position"] == "bottom-left"
    assert data["widget_theme"] == "dark"


@pytest.mark.asyncio
async def test_delete_workspace(client: AsyncClient, auth_headers, test_workspace):
    """Test deleting a workspace."""
    response = await client.delete(
        f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers
    )
    assert response.status_code == 204

    # Verify deleted
    response = await client.get(
        f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers
    )
    assert response.status_code == 404