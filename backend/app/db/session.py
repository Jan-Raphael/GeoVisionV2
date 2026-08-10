"""Database engine and session factory.

One engine and one session factory per process — never per request. Both are
created in the app lifespan and stored on `app.state`.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings


def create_engine_from_settings(settings: Settings) -> AsyncEngine:
    """Build the async engine.

    SQLite needs no pool tuning (it is a local file and pooling options are
    either ignored or actively unhelpful); PostgreSQL does.
    """
    is_sqlite = settings.database_url.startswith("sqlite")
    kwargs: dict[str, object] = {
        "echo": settings.log_level.upper() == "DEBUG",
        "future": True,
    }
    if not is_sqlite:
        kwargs.update(pool_pre_ping=True, pool_size=5, max_overflow=10)

    return create_async_engine(settings.database_url, **kwargs)


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Session factory with `expire_on_commit=False`.

    Without that flag, attribute access on an object after commit triggers a
    fresh SELECT — which raises in async contexts where the session may already
    be closed, and silently costs a query everywhere else.
    """
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )


async def dispose_engine(engine: AsyncEngine) -> None:
    await engine.dispose()


async def session_scope(
    factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Yield a session, rolling back on error and always closing."""
    async with factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
