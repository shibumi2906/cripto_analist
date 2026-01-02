"""User middleware for database access."""

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TelegramUser

from app.core.database.connection import Database
from app.core.database.repositories import UserRepository
from app.utils.logging_config import get_logger

logger = get_logger("bot.middleware.user")


class UserMiddleware(BaseMiddleware):
    """Middleware for user management."""
    
    def __init__(self, database: Database):
        """
        Initialize middleware.
        
        Args:
            database: Database instance
        """
        self.database = database
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any]
    ) -> Any:
        """Process event with user context."""
        if hasattr(event, "from_user") and event.from_user:
            telegram_user: TelegramUser = event.from_user
            
            # Get or create user in database
            async for session in self.database.get_session():
                try:
                    user_repo = UserRepository(session)
                    user = await user_repo.get_or_create(
                        telegram_id=telegram_user.id,
                        username=telegram_user.username,
                        first_name=telegram_user.first_name
                    )
                    data["user"] = user
                    data["session"] = session
                    
                    result = await handler(event, data)
                    return result
                except Exception:
                    # Session will be rolled back by get_session context manager
                    raise
        else:
            return await handler(event, data)

