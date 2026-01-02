"""Logging middleware for request tracking."""

import uuid
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.utils.logging_config import set_request_id, get_logger

logger = get_logger("bot.middleware.logging")


class LoggingMiddleware(BaseMiddleware):
    """Middleware for request ID tracking and logging."""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any]
    ) -> Any:
        """Process event with request ID."""
        request_id = str(uuid.uuid4())
        set_request_id(request_id)
        
        # Log incoming event
        if hasattr(event, "from_user") and event.from_user:
            logger.info(
                f"Event: {event.__class__.__name__} from user {event.from_user.id}",
                extra={"request_id": request_id}
            )
        
        try:
            result = await handler(event, data)
            return result
        except Exception as e:
            logger.error(f"Error processing event: {e}", exc_info=True)
            raise

