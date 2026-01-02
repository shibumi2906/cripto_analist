"""CoinGecko API client (optional, for additional data)."""

from typing import Optional, Dict
import httpx
from loguru import logger

from app.utils.logging_config import get_logger

api_logger = get_logger("api.coingecko")


class CoinGeckoClient:
    """Client for CoinGecko Public API."""
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    def __init__(self, api_key: Optional[str] = None, timeout: int = 10):
        """
        Initialize CoinGecko client.
        
        Args:
            api_key: Optional API key for higher rate limits
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.timeout = timeout
        headers = {}
        if api_key:
            headers["x-cg-demo-api-key"] = api_key
        
        self.client = httpx.AsyncClient(timeout=timeout, headers=headers)
    
    async def get_price(self, coin_id: str, vs_currency: str = "usd") -> Optional[float]:
        """
        Get current price for coin.
        
        Args:
            coin_id: CoinGecko coin ID (e.g., 'bitcoin')
            vs_currency: Target currency (default: 'usd')
        
        Returns:
            Current price or None if not found
        """
        url = f"{self.BASE_URL}/simple/price"
        params = {
            "ids": coin_id,
            "vs_currencies": vs_currency
        }
        
        try:
            api_logger.debug(f"CoinGecko API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if coin_id in data and vs_currency in data[coin_id]:
                price = data[coin_id][vs_currency]
                api_logger.debug(f"CoinGecko price: {coin_id} = {price}")
                return float(price)
            
            return None
            
        except Exception as e:
            api_logger.error(f"CoinGecko API request failed: {coin_id}", exc_info=True)
            return None
    
    async def get_market_data(self, coin_id: str, vs_currency: str = "usd") -> Optional[Dict]:
        """
        Get market data including price, volume, and market cap.
        
        Args:
            coin_id: CoinGecko coin ID
            vs_currency: Target currency
        
        Returns:
            Dict with market data or None
        """
        url = f"{self.BASE_URL}/simple/price"
        params = {
            "ids": coin_id,
            "vs_currencies": vs_currency,
            "include_24hr_vol": "true",
            "include_24hr_change": "true",
            "include_market_cap": "true"
        }
        
        try:
            api_logger.debug(f"CoinGecko market data request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if coin_id in data:
                market_data = data[coin_id]
                api_logger.debug(f"CoinGecko market data: {coin_id}")
                return {
                    "price": market_data.get(vs_currency, 0),
                    "volume_24h": market_data.get(f"{vs_currency}_24h_vol", 0),
                    "change_24h": market_data.get(f"{vs_currency}_24h_change", 0),
                    "market_cap": market_data.get(f"{vs_currency}_market_cap", 0)
                }
            
            return None
            
        except Exception as e:
            api_logger.error(f"CoinGecko market data request failed: {coin_id}", exc_info=True)
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

