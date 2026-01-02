"""CryptoPanic API client for news and events."""

from typing import List, Optional, Dict
import httpx
from datetime import datetime, timedelta, UTC

from app.utils.logging_config import get_logger

api_logger = get_logger("api.cryptopanic")


class CryptoPanicClient:
    """Client for CryptoPanic API."""
    
    BASE_URL = "https://cryptopanic.com/api/v1"
    
    def __init__(self, api_key: Optional[str] = None, timeout: int = 10):
        """
        Initialize CryptoPanic client.
        
        Args:
            api_key: Optional API key for higher rate limits
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get_news(
        self,
        symbol: Optional[str] = None,
        filter: str = "hot",
        limit: int = 30
    ) -> List[Dict]:
        """
        Get news from CryptoPanic.
        
        Args:
            symbol: Optional symbol filter (e.g., 'BTC')
            filter: Filter type ('hot', 'rising', 'bullish', 'bearish')
            limit: Number of news items to return
        
        Returns:
            List of news items
        """
        url = f"{self.BASE_URL}/posts"
        params = {
            "filter": filter,
            "limit": limit
        }
        
        if self.api_key:
            params["auth_token"] = self.api_key
        
        if symbol:
            params["currencies"] = symbol.upper()
        
        try:
            api_logger.debug(f"CryptoPanic API request: GET {url}", extra={"params": params})
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if "results" in data:
                api_logger.debug(f"CryptoPanic news: {len(data['results'])} items")
                return data["results"]
            
            return []
            
        except Exception as e:
            api_logger.error(f"CryptoPanic API request failed", exc_info=True)
            return []
    
    async def get_risk_events(self, symbol: Optional[str] = None) -> Dict:
        """
        Analyze news for high-severity risk events.
        
        Args:
            symbol: Optional symbol filter
        
        Returns:
            Dict with risk metrics:
            - high_severity_count: Number of high-severity events
            - mention_spike: Boolean if mentions spiked
            - risk_keywords: List of risk keywords found
        """
        # Get recent news
        news = await self.get_news(symbol=symbol, filter="hot", limit=50)
        
        # High-severity keywords
        risk_keywords = [
            "hack", "exploit", "breach", "security",
            "delist", "delisting", "ban", "regulation",
            "lawsuit", "fine", "investigation", "fraud",
            "scam", "rug pull", "liquidation", "crash"
        ]
        
        high_severity_count = 0
        risk_keywords_found = []
        
        for item in news:
            title = item.get("title", "").lower()
            metadata = item.get("metadata", {})
            
            # Check for risk keywords
            for keyword in risk_keywords:
                if keyword in title:
                    high_severity_count += 1
                    if keyword not in risk_keywords_found:
                        risk_keywords_found.append(keyword)
                    break
        
        # Check for mention spike (more than 20 news in last 24h)
        recent_count = 0
        now = datetime.now(UTC)
        for item in news:
            created = item.get("created_at")
            if created:
                try:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    if created_dt.tzinfo is None:
                        created_dt = created_dt.replace(tzinfo=UTC)
                    if (now - created_dt) < timedelta(hours=24):
                        recent_count += 1
                except:
                    pass
        
        mention_spike = recent_count > 20
        
        api_logger.debug(
            f"CryptoPanic risk analysis: {high_severity_count} high-severity, "
            f"spike: {mention_spike}"
        )
        
        return {
            "high_severity_count": high_severity_count,
            "mention_spike": mention_spike,
            "risk_keywords": risk_keywords_found,
            "recent_news_count": recent_count
        }
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

