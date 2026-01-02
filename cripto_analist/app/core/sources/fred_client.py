"""FRED (Federal Reserve Economic Data) API client."""

from typing import Optional, Dict
import httpx

from app.utils.logging_config import get_logger

api_logger = get_logger("api.fred")


class FREDClient:
    """Client for FRED API (macroeconomic data)."""
    
    BASE_URL = "https://api.stlouisfed.org/fred"
    
    def __init__(self, api_key: Optional[str] = None, timeout: int = 10):
        """
        Initialize FRED client.
        
        Args:
            api_key: FRED API key (required for most endpoints)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get_series(self, series_id: str, limit: int = 1) -> Optional[Dict]:
        """
        Get economic series data.
        
        Args:
            series_id: FRED series ID (e.g., 'FEDFUNDS' for Fed Funds Rate)
            limit: Number of observations to return
        
        Returns:
            Dict with series data or None
        """
        if not self.api_key:
            api_logger.warning("FRED API key not provided, skipping request")
            return None
        
        url = f"{self.BASE_URL}/series/observations"
        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "limit": limit,
            "sort_order": "desc"
        }
        
        try:
            api_logger.debug(f"FRED API request: GET {url}", extra={"series_id": series_id})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "observations" in data and len(data["observations"]) > 0:
                latest = data["observations"][0]
                api_logger.debug(f"FRED series {series_id} retrieved")
                return latest
            
            return None
            
        except Exception as e:
            api_logger.error(f"FRED API request failed: {series_id}", exc_info=True)
            return None
    
    async def get_liquidity_conditions(self) -> Optional[Dict]:
        """
        Get liquidity conditions indicators.
        
        Returns:
            Dict with liquidity metrics:
            - fed_funds_rate: Fed Funds Rate
            - tight_liquidity: Boolean if liquidity is tight
        """
        # Get Fed Funds Rate
        fed_funds = await self.get_series("FEDFUNDS")
        
        if not fed_funds:
            return None
        
        try:
            rate = float(fed_funds.get("value", 0))
            # Consider rates > 4% as "tight liquidity"
            tight_liquidity = rate > 4.0
            
            api_logger.debug(f"FRED liquidity: Fed Funds Rate = {rate}%, tight = {tight_liquidity}")
            
            return {
                "fed_funds_rate": rate,
                "tight_liquidity": tight_liquidity
            }
        except (ValueError, TypeError):
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

