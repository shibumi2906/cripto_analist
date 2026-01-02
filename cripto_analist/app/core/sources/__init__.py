"""Data sources (API clients)."""

from app.core.sources.binance_client import BinanceClient
from app.core.sources.coingecko_client import CoinGeckoClient
from app.core.sources.fear_greed_client import FearGreedClient
from app.core.sources.cryptopanic_client import CryptoPanicClient
from app.core.sources.coinglass_client import CoinGlassClient
from app.core.sources.geckoterminal_client import GeckoTerminalClient
from app.core.sources.fred_client import FREDClient

__all__ = [
    "BinanceClient",
    "CoinGeckoClient",
    "FearGreedClient",
    "CryptoPanicClient",
    "CoinGlassClient",
    "GeckoTerminalClient",
    "FREDClient",
]

