"""Database connection and session management."""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.core.database.models import Base
from app.utils.logging_config import get_logger

db_logger = get_logger("database")


class Database:
    """Database connection manager."""
    
    def __init__(self, database_url: str):
        """
        Initialize database.
        
        Args:
            database_url: Database URL (e.g., postgresql+asyncpg://...)
        """
        self.engine = create_async_engine(
            database_url,
            poolclass=NullPool,  # Use NullPool for async
            echo=False
        )
        self.session_factory = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    async def create_tables(self):
        """Create all database tables."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        db_logger.info("Database tables created")
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session."""
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def close(self):
        """Close database connections."""
        await self.engine.dispose()
        db_logger.info("Database connections closed")

