"""Main entry point for the bot."""

import asyncio
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.handlers import (
    start_router,
    analysis_router,
    watchlist_router,
    settings_router
)
from app.bot.middlewares import LoggingMiddleware, UserMiddleware
from app.core.database.connection import Database
from app.core.sources.binance_client import BinanceClient
from app.core.sources.fear_greed_client import FearGreedClient
from app.core.llm.client import LLMClient
from app.services.risk_analysis_service import RiskAnalysisService
from app.utils.config import settings
from app.utils.logging_config import setup_logging, get_logger

logger = get_logger("main")


async def main():
    """Main function."""
    # Setup logging
    log_dir = Path(settings.log_dir)
    setup_logging(log_dir)
    logger.info("Starting Crypto Risk Analysis Bot")
    
    # Initialize database
    database = Database(settings.database_url)
    await database.create_tables()
    logger.info("Database initialized")
    
    # Initialize API clients
    binance_client = BinanceClient()
    fear_greed_client = FearGreedClient()
    llm_client = LLMClient(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        base_url=settings.openai_base_url
    )
    
    # Initialize service
    risk_service = RiskAnalysisService(
        binance_client=binance_client,
        fear_greed_client=fear_greed_client,
        llm_client=llm_client
    )
    
    # Initialize bot
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Register middlewares
    dp.message.middleware(LoggingMiddleware())
    dp.message.middleware(UserMiddleware(database))
    
    # Register routers
    dp.include_router(start_router)
    dp.include_router(analysis_router)
    dp.include_router(watchlist_router)
    dp.include_router(settings_router)
    
    # Store service in bot context
    bot["risk_service"] = risk_service
    bot["database"] = database
    
    logger.info("Bot initialized, starting polling...")
    
    try:
        # Start polling
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    finally:
        # Cleanup
        await binance_client.close()
        await fear_greed_client.close()
        await database.close()
        await bot.session.close()
        logger.info("Bot shutdown complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)

