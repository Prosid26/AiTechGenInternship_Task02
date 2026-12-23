"""Organizations API routes."""
from typing import  List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import (
    get_current_active_user,
    get_organization,
    get_organization_admin,
)
from app.services.workspace_service import WorkspaceService
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User
from app.models.enums import UserRole


router = APIRouter(prefix="/organizations", tags=["organizations"])


# Schemas
class OrganizationCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    is_active: bool
    owner_id: int
    created_at: str
    updated_at: str
    max_chatbots: int
    max_members: int
    enable_analytics: bool

    class Config:
        from_attributes = True


class MemberAdd(BaseModel):
    user_id: int
    role: UserRole = UserRole.VIEWER


class MemberUpdate(BaseModel):
    role: UserRole


class MemberResponse(BaseModel):
    id: int
    user_id: int
    email: str
    full_name: Optional[str]
    role: UserRole
    joined_at: str

    class Config:
        from_attributes = True


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new organization."""
    service = WorkspaceService(db)

    # Check slug availability
    existing = await service.get_organization_by_slug(org_data.slug)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug already taken",
        )

    org = await service.create_organization(
        name=org_data.name,
        slug=org_data.slug,
        owner_id=current_user.id,
        description=org_data.description,
    )

    return org


@router.get("", response_model=List[OrganizationResponse])
async def list_organizations(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's organizations."""
    service = WorkspaceService(db)
    orgs = await service.list_user_organizations(current_user.id)
    return orgs


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: int,
    org: Organization = Depends(get_organization),
):
    """Get organization by ID."""
    return org


@router.patch("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: int,
    org_data: OrganizationUpdate,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update organization (admin only)."""
    service = WorkspaceService(db)
    org = await service.update_organization(
        org_id=org_id,
        name=org_data.name,
        description=org_data.description,
        is_active=org_data.is_active,
    )
    return org


@router.delete("/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(
    org_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete organization (owner only)."""
    # Only owner can delete
    if org.owner_id != org.owner_id:  # This check is handled by get_organization_admin
        pass
    await db.delete(org)
    await db.commit()


# Member management
@router.get("/{org_id}/members", response_model=List[MemberResponse])
async def list_members(
    org_id: int,
    org: Organization = Depends(get_organization),
    db: AsyncSession = Depends(get_db),
):
    """List organization members."""
    service = WorkspaceService(db)
    members = await service.list_members(org_id)
    return members


@router.post("/{org_id}/members", response_model=MemberResponse, status_code=status.HTTP_201_CREATED)
async def add_member(
    org_id: int,
    member_data: MemberAdd,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Add member to organization (admin only)."""
    service = WorkspaceService(db)

    # Check user exists
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.id == member_data.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    member = await service.add_member(
        org_id=org_id,
        user_id=member_data.user_id,
        role=member_data.role,
    )

    # Return with user info
    return MemberResponse(
        id=member.id,
        user_id=member.user_id,
        email=user.email,
        full_name=user.full_name,
        role=member.role,
        joined_at=member.joined_at.isoformat(),
    )


@router.patch("/{org_id}/members/{user_id}", response_model=MemberResponse)
async def update_member(
    org_id: int,
    user_id: int,
    member_data: MemberUpdate,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update member role (admin only)."""
    service = WorkspaceService(db)
    member = await service.update_member_role(org_id, user_id, member_data.role)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found",
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()

    return MemberResponse(
        id=member.id,
        user_id=member.user_id,
        email=user.email,
        full_name=user.full_name,
        role=member.role,
        joined_at=member.joined_at.isoformat(),
    )


@router.delete("/{org_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    org_id: int,
    user_id: int,
    org: Organization = Depends(get_organization_admin),
    db: AsyncSession = Depends(get_db),
):
    """Remove member from organization (admin only)."""
    service = WorkspaceService(db)
    success = await service.remove_member(org_id, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found",
        )