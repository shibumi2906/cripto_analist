"""Database repositories."""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.core.database.models import User, Watchlist, UserMode


class UserRepository:
    """Repository for User operations."""
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: Async SQLAlchemy session
        """
        self.session = session
    
    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID."""
        result = await self.session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()
    
    async def create(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        user_mode: UserMode = UserMode.THINKING_TO_BUY
    ) -> User:
        """Create new user."""
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            user_mode=user_mode
        )
        self.session.add(user)
        await self.session.flush()
        return user
    
    async def get_or_create(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None
    ) -> User:
        """Get existing user or create new one."""
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            user = await self.create(telegram_id, username, first_name)
        else:
            # Update username/first_name if changed
            if username and user.username != username:
                user.username = username
            if first_name and user.first_name != first_name:
                user.first_name = first_name
            await self.session.flush()
        return user
    
    async def update_mode(self, telegram_id: int, user_mode: UserMode) -> Optional[User]:
        """Update user mode."""
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            user.user_mode = user_mode
            await self.session.flush()
        return user


class WatchlistRepository:
    """Repository for Watchlist operations."""
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: Async SQLAlchemy session
        """
        self.session = session
    
    async def get_by_user(self, user_id: int) -> List[Watchlist]:
        """Get all watchlist items for user."""
        result = await self.session.execute(
            select(Watchlist).where(Watchlist.user_id == user_id)
        )
        return list(result.scalars().all())
    
    async def add(self, user_id: int, symbol: str) -> Watchlist:
        """Add symbol to watchlist."""
        watchlist_item = Watchlist(user_id=user_id, symbol=symbol.upper())
        self.session.add(watchlist_item)
        await self.session.flush()
        return watchlist_item
    
    async def remove(self, user_id: int, symbol: str) -> bool:
        """Remove symbol from watchlist."""
        result = await self.session.execute(
            delete(Watchlist).where(
                Watchlist.user_id == user_id,
                Watchlist.symbol == symbol.upper()
            )
        )
        return result.rowcount > 0
    
    async def exists(self, user_id: int, symbol: str) -> bool:
        """Check if symbol exists in user's watchlist."""
        result = await self.session.execute(
            select(Watchlist).where(
                Watchlist.user_id == user_id,
                Watchlist.symbol == symbol.upper()
            )
        )
        return result.scalar_one_or_none() is not None

