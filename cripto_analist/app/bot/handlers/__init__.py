"""Bot handlers."""

from app.bot.handlers.start import router as start_router
from app.bot.handlers.analysis import router as analysis_router
from app.bot.handlers.watchlist import router as watchlist_router
from app.bot.handlers.settings import router as settings_router

__all__ = [
    "start_router",
    "analysis_router",
    "watchlist_router",
    "settings_router",
]

