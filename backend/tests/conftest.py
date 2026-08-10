"""Shared test fixtures."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings
from app.main import create_app
from app.models.base import Base


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(
        environment="development",
        database_url="sqlite+aiosqlite:///:memory:",
        backend_secret_key="test-secret-key",
    )


@pytest_asyncio.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    """In-memory database, created and dropped per test.

    StaticPool keeps every connection pointed at the same in-memory database —
    without it each connection gets its own empty one and nothing persists
    across a single test.
    """
    from sqlalchemy.pool import StaticPool

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """Authenticated-agnostic client. Sends no credentials.

    Public endpoints must be tested without a token — it is easy to accidentally
    verify them while authenticated and miss that they require auth.
    """
    app = create_app()
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
