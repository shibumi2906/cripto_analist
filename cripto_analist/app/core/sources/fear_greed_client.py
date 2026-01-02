"""Fear & Greed Index API client."""

from typing import Optional
import httpx
from loguru import logger

from app.utils.logging_config import get_logger

api_logger = get_logger("api.fear_greed")


class FearGreedClient:
    """Client for Alternative.me Fear & Greed Index API."""
    
    BASE_URL = "https://api.alternative.me/fng"
    
    def __init__(self, timeout: int = 10):
        """
        Initialize Fear & Greed client.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get_index(self) -> Optional[int]:
        """
        Get current Fear & Greed Index.
        
        Returns:
            Index value (0-100) or None if unavailable
        """
        url = f"{self.BASE_URL}"
        params = {"limit": 1}
        
        try:
            api_logger.debug(f"Fear & Greed API request: GET {url}")
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                index_value = int(data["data"][0]["value"])
                api_logger.debug(f"Fear & Greed Index: {index_value}")
                return index_value
            
            return None
            
        except Exception as e:
            api_logger.error("Fear & Greed API request failed", exc_info=True)
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

