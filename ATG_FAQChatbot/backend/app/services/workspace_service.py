"""Organization and Chatbot service."""
from typing import  List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.chatbot import Chatbot
from app.models.user import User
from app.models.enums import UserRole
from app.core.security import get_password_hash, generate_widget_key


class WorkspaceService:
    """Service for organization and chatbot operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ==================== Organization ====================

    async def create_organization(
        self,
        name: str,
        slug: str,
        owner_id: int,
        description: str = None,
    ) -> Organization:
        """Create a new organization."""
        org = Organization(
            name=name,
            slug=slug,
            description=description,
            owner_id=owner_id,
        )
        self.db.add(org)
        await self.db.flush()

        # Add owner as member
        member = OrganizationMember(
            organization_id=org.id,
            user_id=owner_id,
            role=UserRole.OWNER,
        )
        self.db.add(member)

        # Create default chatbot
        chatbot = Chatbot(
            name=f"{name} Bot",
            slug="default",
            organization_id=org.id,
        )
        self.db.add(chatbot)

        await self.db.commit()
        await self.db.refresh(org)
        return org

    async def get_organization(self, org_id: int) -> Optional[Organization]:
        """Get organization by ID."""
        result = await self.db.execute(
            select(Organization).where(Organization.id == org_id)
        )
        return result.scalar_one_or_none()

    async def get_organization_by_slug(self, slug: str) -> Optional[Organization]:
        """Get organization by slug."""
        result = await self.db.execute(
            select(Organization).where(Organization.slug == slug)
        )
        return result.scalar_one_or_none()

    async def list_user_organizations(self, user_id: int) -> List[Organization]:
        """List organizations for a user."""
        result = await self.db.execute(
            select(Organization)
            .join(OrganizationMember)
            .where(OrganizationMember.user_id == user_id, Organization.is_active == True)
        )
        return list(result.scalars().all())

    async def update_organization(
        self,
        org_id: int,
        name: str = None,
        description: str = None,
        is_active: bool = None,
    ) -> Optional[Organization]:
        """Update organization."""
        org = await self.get_organization(org_id)
        if not org:
            return None

        if name is not None:
            org.name = name
        if description is not None:
            org.description = description
        if is_active is not None:
            org.is_active = is_active

        await self.db.commit()
        await self.db.refresh(org)
        return org

    # ==================== Organization Members ====================

    async def add_member(
        self,
        org_id: int,
        user_id: int,
        role: UserRole = UserRole.VIEWER,
        invited_by: int = None,
    ) -> OrganizationMember:
        """Add member to organization."""
        member = OrganizationMember(
            organization_id=org_id,
            user_id=user_id,
            role=role,
            invited_by=invited_by,
        )
        self.db.add(member)
        await self.db.commit()
        await self.db.refresh(member)
        return member

    async def remove_member(self, org_id: int, user_id: int) -> bool:
        """Remove member from organization."""
        result = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False

        await self.db.delete(member)
        await self.db.commit()
        return True

    async def update_member_role(
        self, org_id: int, user_id: int, role: UserRole
    ) -> Optional[OrganizationMember]:
        """Update member role."""
        result = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return None

        member.role = role
        await self.db.commit()
        await self.db.refresh(member)
        return member

    async def list_members(self, org_id: int) -> List[OrganizationMember]:
        """List organization members."""
        result = await self.db.execute(
            select(OrganizationMember)
            .options(selectinload(OrganizationMember.user))
            .where(OrganizationMember.organization_id == org_id)
        )
        return list(result.scalars().all())

    # ==================== Chatbot ====================

    async def create_chatbot(
        self,
        organization_id: int,
        name: str,
        slug: str,
        description: str = None,
    ) -> Chatbot:
        """Create a new chatbot."""
        chatbot = Chatbot(
            name=name,
            slug=slug,
            description=description,
            organization_id=organization_id,
        )
        self.db.add(chatbot)
        await self.db.commit()
        await self.db.refresh(chatbot)
        return chatbot

    async def get_chatbot(self, chatbot_id: int) -> Optional[Chatbot]:
        """Get chatbot by ID."""
        result = await self.db.execute(
            select(Chatbot).where(Chatbot.id == chatbot_id)
        )
        return result.scalar_one_or_none()

    async def get_chatbot_by_slug(self, organization_id: int, slug: str) -> Optional[Chatbot]:
        """Get chatbot by slug within organization."""
        result = await self.db.execute(
            select(Chatbot).where(
                Chatbot.organization_id == organization_id,
                Chatbot.slug == slug,
            )
        )
        return result.scalar_one_or_none()

    async def list_chatbots(
        self, organization_id: int, active_only: bool = True
    ) -> List[Chatbot]:
        """List chatbots for an organization."""
        stmt = select(Chatbot).where(Chatbot.organization_id == organization_id)
        if active_only:
            stmt = stmt.where(Chatbot.is_active == True)
        stmt = stmt.order_by(Chatbot.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update_chatbot(
        self,
        chatbot_id: int,
        name: str = None,
        description: str = None,
        is_active: bool = None,
        allowed_domains: List[str] = None,
        system_prompt: str = None,
        **kwargs,
    ) -> Optional[Chatbot]:
        """Update chatbot settings."""
        chatbot = await self.get_chatbot(chatbot_id)
        if not chatbot:
            return None

        if name is not None:
            chatbot.name = name
        if description is not None:
            chatbot.description = description
        if is_active is not None:
            chatbot.is_active = is_active
        if allowed_domains is not None:
            chatbot.allowed_domains = allowed_domains
        if system_prompt is not None:
            chatbot.system_prompt = system_prompt

        # Update other settings
        for key, value in kwargs.items():
            if hasattr(chatbot, key):
                setattr(chatbot, key, value)

        await self.db.commit()
        await self.db.refresh(chatbot)
        return chatbot

    async def delete_chatbot(self, chatbot_id: int) -> bool:
        """Delete a chatbot."""
        chatbot = await self.get_chatbot(chatbot_id)
        if not chatbot:
            return False

        await self.db.delete(chatbot)
        await self.db.commit()
        return True

    # ==================== Widget Keys ====================

    async def create_widget_key(
        self,
        chatbot_id: int,
        name: str,
    ) -> tuple[str, str]:
        """Create a widget key pair."""
        import secrets

        public_key = f"{settings.WIDGET_KEY_PREFIX}_{secrets.token_urlsafe(16)}"
        secret_key = f"cfq_sec_{secrets.token_urlsafe(32)}"

        from app.models.widget_key import WidgetKey
        widget_key = WidgetKey(
            public_key=public_key,
            secret_key=secret_key,
            name=name,
            chatbot_id=chatbot_id,
        )
        self.db.add(widget_key)
        await self.db.commit()
        await self.db.refresh(widget_key)

        return public_key, secret_key

    async def list_widget_keys(self, chatbot_id: int) -> List:
        """List widget keys for a chatbot."""
        from app.models.widget_key import WidgetKey
        result = await self.db.execute(
            select(WidgetKey).where(WidgetKey.chatbot_id == chatbot_id)
        )
        return list(result.scalars().all())

    async def revoke_widget_key(self, key_id: int, chatbot_id: int) -> bool:
        """Revoke a widget key."""
        from app.models.widget_key import WidgetKey
        result = await self.db.execute(
            select(WidgetKey).where(
                WidgetKey.id == key_id,
                WidgetKey.chatbot_id == chatbot_id,
            )
        )
        key = result.scalar_one_or_none()
        if not key:
            return False

        key.is_active = False
        await self.db.commit()
        return True