"""Test configuration and fixtures."""
import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings
from app.models.user import User
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.chatbot import Chatbot
from app.models.faq import FAQ
from app.models.enums import UserRole, ContentStatus
from app.core.security import get_password_hash, create_access_token


# Test database URL (SQLite in memory for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async_session = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def client(test_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with overridden database dependency."""
    async def override_get_db():
        yield test_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def test_user(test_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpassword"),
        full_name="Test User",
        is_active=True,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def test_superuser(test_session: AsyncSession) -> User:
    """Create a test superuser."""
    user = User(
        email="admin@example.com",
        hashed_password=get_password_hash("adminpassword"),
        full_name="Admin User",
        is_active=True,
        is_superuser=True,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def test_organization(
    test_session: AsyncSession, test_user: User
) -> Organization:
    """Create a test organization."""
    org = Organization(
        name="Test Organization",
        slug="test-org",
        description="Test organization",
        owner_id=test_user.id,
    )
    test_session.add(org)
    await test_session.flush()

    # Add owner as member
    member = OrganizationMember(
        organization_id=org.id,
        user_id=test_user.id,
        role=UserRole.OWNER,
    )
    test_session.add(member)

    await test_session.commit()
    await test_session.refresh(org)
    return org


@pytest_asyncio.fixture(scope="function")
async def test_chatbot(
    test_session: AsyncSession, test_organization: Organization
) -> Chatbot:
    """Create a test chatbot."""
    chatbot = Chatbot(
        name="Test Chatbot",
        slug="test-bot",
        organization_id=test_organization.id,
    )
    test_session.add(chatbot)
    await test_session.commit()
    await test_session.refresh(chatbot)
    return chatbot


@pytest_asyncio.fixture(scope="function")
async def test_faq(
    test_session: AsyncSession, test_chatbot: Chatbot
) -> FAQ:
    """Create a test FAQ."""
    faq = FAQ(
        question="What is the return policy?",
        answer="You can return items within 30 days for a full refund.",
        category="returns",
        status=ContentStatus.PUBLISHED,
        chatbot_id=test_chatbot.id,
    )
    test_session.add(faq)
    await test_session.commit()
    await test_session.refresh(faq)
    return faq


@pytest_asyncio.fixture(scope="function")
def auth_headers(test_user: User) -> dict:
    """Create authentication headers for test user."""
    token = create_access_token(data={"sub": str(test_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture(scope="function")
def superuser_auth_headers(test_superuser: User) -> dict:
    """Create authentication headers for superuser."""
    token = create_access_token(data={"sub": str(test_superuser.id)})
    return {"Authorization": f"Bearer {token}"}