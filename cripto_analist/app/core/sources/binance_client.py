"""Binance API client for market data."""

from typing import List, Optional
import httpx
from loguru import logger

from app.utils.logging_config import get_logger

api_logger = get_logger("api.binance")


class BinanceClient:
    """Client for Binance Public API."""
    
    BASE_URL = "https://api.binance.com/api/v3"
    
    def __init__(self, timeout: int = 10):
        """
        Initialize Binance client.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get_klines(
        self,
        symbol: str,
        interval: str = "1h",
        limit: int = 100
    ) -> List[dict]:
        """
        Get kline/candlestick data.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            interval: Kline interval (1m, 5m, 1h, 1d, etc.)
            limit: Number of klines to return (max 1000)
        
        Returns:
            List of kline data
        """
        url = f"{self.BASE_URL}/klines"
        params = {
            "symbol": symbol.upper(),
            "interval": interval,
            "limit": min(limit, 1000)
        }
        
        try:
            api_logger.debug(f"Binance API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            api_logger.debug(
                f"Binance API response: {len(data)} klines",
                extra={"symbol": symbol, "interval": interval}
            )
            
            # Binance kline format: [Open time, Open, High, Low, Close, Volume, ...]
            return data
            
        except httpx.HTTPStatusError as e:
            api_logger.error(
                f"Binance API error: {e.response.status_code}",
                extra={"url": url, "params": params}
            )
            raise
        except Exception as e:
            api_logger.error(f"Binance API request failed", exc_info=True)
            raise
    
    async def get_ticker_price(self, symbol: str) -> float:
        """
        Get current price for symbol.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
        
        Returns:
            Current price
        """
        url = f"{self.BASE_URL}/ticker/price"
        params = {"symbol": symbol.upper()}
        
        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            price = float(data["price"])
            
            api_logger.debug(f"Binance price: {symbol} = {price}")
            
            return price
            
        except Exception as e:
            api_logger.error(f"Binance price request failed: {symbol}", exc_info=True)
            raise
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

