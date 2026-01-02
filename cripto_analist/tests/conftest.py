"""Pytest configuration and fixtures."""

import pytest
import asyncio
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database.models import Base
from app.core.database.connection import Database


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_database() -> AsyncGenerator[Database, None]:
    """Create test database."""
    # Use in-memory SQLite for tests
    database_url = "sqlite+aiosqlite:///:memory:"
    database = Database(database_url)
    
    # Create tables
    async with database.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield database
    
    await database.close()


@pytest.fixture
async def test_session(test_database) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async for session in test_database.get_session():
        yield session

