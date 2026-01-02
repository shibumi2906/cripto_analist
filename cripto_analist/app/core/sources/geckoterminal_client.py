"""GeckoTerminal API client for DEX liquidity data."""

from typing import Optional, Dict
import httpx

from app.utils.logging_config import get_logger

api_logger = get_logger("api.geckoterminal")


class GeckoTerminalClient:
    """Client for GeckoTerminal API (DEX data)."""
    
    BASE_URL = "https://api.geckoterminal.com/api/v2"
    
    def __init__(self, timeout: int = 10):
        """
        Initialize GeckoTerminal client.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get_pool_data(self, network: str, address: str) -> Optional[Dict]:
        """
        Get pool data for DEX liquidity.
        
        Args:
            network: Network name (e.g., 'eth', 'bsc')
            address: Pool address
        
        Returns:
            Dict with pool data or None
        """
        url = f"{self.BASE_URL}/networks/{network}/pools/{address}"
        
        try:
            api_logger.debug(f"GeckoTerminal API request: GET {url}")
            
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data and "attributes" in data["data"]:
                pool_data = data["data"]["attributes"]
                api_logger.debug(f"GeckoTerminal pool data retrieved")
                return pool_data
            
            return None
            
        except Exception as e:
            api_logger.error(f"GeckoTerminal API request failed", exc_info=True)
            return None
    
    async def get_token_pools(self, network: str, token_address: str) -> Optional[Dict]:
        """
        Get pools for a token.
        
        Args:
            network: Network name (e.g., 'eth', 'bsc')
            token_address: Token contract address
        
        Returns:
            Dict with pools data or None
        """
        url = f"{self.BASE_URL}/networks/{network}/tokens/{token_address}/pools"
        
        try:
            api_logger.debug(f"GeckoTerminal API request: GET {url}")
            
            response = await self.client.get(url)
            response.raise_for_status()
            
            data = response.json()
            
            if "data" in data:
                api_logger.debug(f"GeckoTerminal pools: {len(data['data'])} pools")
                return data
            
            return None
            
        except Exception as e:
            api_logger.error(f"GeckoTerminal API request failed", exc_info=True)
            return None
    
    async def get_liquidity_metrics(self, network: str, token_address: str) -> Optional[Dict]:
        """
        Get liquidity metrics for risk analysis.
        
        Args:
            network: Network name
            token_address: Token contract address
        
        Returns:
            Dict with liquidity metrics:
            - total_liquidity: Total liquidity
            - liquidity_change_24h: 24h change
            - volume_24h: 24h volume
            - volume_spike: Boolean if volume spiked
        """
        pools_data = await self.get_token_pools(network, token_address)
        
        if not pools_data or "data" not in pools_data:
            return None
        
        pools = pools_data["data"]
        if not pools:
            return None
        
        # Aggregate liquidity from all pools
        total_liquidity = 0
        total_volume_24h = 0
        
        for pool in pools:
            attrs = pool.get("attributes", {})
            total_liquidity += float(attrs.get("reserve_in_usd", 0))
            total_volume_24h += float(attrs.get("volume_usd", {}).get("h24", 0))
        
        # Simple spike detection (would need historical data for better analysis)
        volume_spike = total_volume_24h > 1000000  # Threshold
        
        api_logger.debug(
            f"GeckoTerminal liquidity: {total_liquidity:.2f} USD, "
            f"volume: {total_volume_24h:.2f} USD"
        )
        
        return {
            "total_liquidity": total_liquidity,
            "volume_24h": total_volume_24h,
            "volume_spike": volume_spike,
            "pools_count": len(pools)
        }
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

