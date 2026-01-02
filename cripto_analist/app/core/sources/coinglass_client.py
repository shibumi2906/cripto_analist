"""CoinGlass API client for derivatives data."""

from typing import Optional, Dict
import httpx

from app.utils.logging_config import get_logger

api_logger = get_logger("api.coinglass")


class CoinGlassClient:
    """Client for CoinGlass API (derivatives data)."""
    
    BASE_URL = "https://open-api.coinglass.com/public/v2"
    
    def __init__(self, api_key: Optional[str] = None, timeout: int = 10):
        """
        Initialize CoinGlass client.
        
        Args:
            api_key: Optional API key for higher rate limits
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.timeout = timeout
        headers = {}
        if api_key:
            headers["coinglassSecret"] = api_key
        
        self.client = httpx.AsyncClient(timeout=timeout, headers=headers)
    
    async def get_funding_rate(self, symbol: str) -> Optional[Dict]:
        """
        Get funding rate data for symbol.
        
        Args:
            symbol: Trading pair (e.g., 'BTC')
        
        Returns:
            Dict with funding rate data or None
        """
        url = f"{self.BASE_URL}/indicator/funding"
        params = {"symbol": symbol.upper()}
        
        try:
            api_logger.debug(f"CoinGlass API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                funding_data = data["data"][0]
                api_logger.debug(f"CoinGlass funding rate: {symbol}")
                return funding_data
            
            return None
            
        except Exception as e:
            api_logger.error(f"CoinGlass API request failed: {symbol}", exc_info=True)
            return None
    
    async def get_open_interest(self, symbol: str) -> Optional[Dict]:
        """
        Get open interest data for symbol.
        
        Args:
            symbol: Trading pair (e.g., 'BTC')
        
        Returns:
            Dict with OI data or None
        """
        url = f"{self.BASE_URL}/indicator/openInterest"
        params = {"symbol": symbol.upper()}
        
        try:
            api_logger.debug(f"CoinGlass API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                oi_data = data["data"][0]
                api_logger.debug(f"CoinGlass OI: {symbol}")
                return oi_data
            
            return None
            
        except Exception as e:
            api_logger.error(f"CoinGlass API request failed: {symbol}", exc_info=True)
            return None
    
    async def get_long_short_ratio(self, symbol: str) -> Optional[Dict]:
        """
        Get long/short ratio data.
        
        Args:
            symbol: Trading pair (e.g., 'BTC')
        
        Returns:
            Dict with long/short data or None
        """
        url = f"{self.BASE_URL}/indicator/longShort"
        params = {"symbol": symbol.upper()}
        
        try:
            api_logger.debug(f"CoinGlass API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                ls_data = data["data"][0]
                api_logger.debug(f"CoinGlass long/short: {symbol}")
                return ls_data
            
            return None
            
        except Exception as e:
            api_logger.error(f"CoinGlass API request failed: {symbol}", exc_info=True)
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

