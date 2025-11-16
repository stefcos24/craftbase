import asyncio
import uuid

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.main import app
from app.db.session import get_db
from app.db.base import Base
from app.core.config import settings
from app.models.user import User

engine_test = create_async_engine(settings.test_database_url, future=True)
TestingSessionLocal = sessionmaker(
    bind=engine_test,
    expire_on_commit=False,
    class_=AsyncSession
)

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for all tests."""
    loop = asyncio.get_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_db():
    """Recreate tables before each test."""
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture()
async def db_session():
    """Provide a fresh database session per test."""
    async with TestingSessionLocal() as session:
        yield session

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture()
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

@pytest.fixture
def create_test_user(db_session: AsyncSession):
    """Fixture that returns a function for creating test users with unique emails."""
    async def _create_user(
        *,
        email: str | None = None,
        password: str = "password123",
        first_name: str = "Test",
        last_name: str = "User",
        role: str = "customer",
    ):
        if email is None:
            email = f"user-{uuid.uuid4()}@example.com"

        user = User(
            email=email,
            password=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            role=role,
        )

        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        return user

    return _create_user
