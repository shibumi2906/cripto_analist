"""Integration tests for API clients."""

import pytest
import respx

from app.core.sources.binance_client import BinanceClient
from app.core.sources.fear_greed_client import FearGreedClient


@pytest.mark.asyncio
@respx.mock
async def test_binance_client_get_klines():
    """Test Binance client klines retrieval."""
    mock_klines = [
        [
            1000000000000,
            "50000.0",  # open
            "51000.0",  # high
            "49000.0",  # low
            "50500.0",  # close
            "1000.0",   # volume
            1000000000000 + 3600000,
            "0",
            "0",
            "0",
            "0",
            "0"
        ]
    ] * 10
    
    respx.get("https://api.binance.com/api/v3/klines").mock(
        return_value=respx.MockResponse(200, json=mock_klines)
    )
    
    client = BinanceClient()
    klines = await client.get_klines("BTCUSDT", interval="1h", limit=10)
    
    assert len(klines) == 10
    assert float(klines[0][4]) == 50500.0  # close price
    
    await client.close()


@pytest.mark.asyncio
@respx.mock
async def test_binance_client_get_price():
    """Test Binance client price retrieval."""
    mock_price = {"symbol": "BTCUSDT", "price": "50000.0"}
    
    respx.get("https://api.binance.com/api/v3/ticker/price").mock(
        return_value=respx.MockResponse(200, json=mock_price)
    )
    
    client = BinanceClient()
    price = await client.get_ticker_price("BTCUSDT")
    
    assert price == 50000.0
    
    await client.close()


@pytest.mark.asyncio
@respx.mock
async def test_fear_greed_client_get_index():
    """Test Fear & Greed client index retrieval."""
    mock_response = {
        "name": "Fear and Greed Index",
        "data": [
            {
                "value": "75",
                "value_classification": "Extreme Greed",
                "timestamp": "1234567890"
            }
        ]
    }
    
    respx.get("https://api.alternative.me/fng").mock(
        return_value=respx.MockResponse(200, json=mock_response)
    )
    
    client = FearGreedClient()
    index = await client.get_index()
    
    assert index == 75
    
    await client.close()


@pytest.mark.asyncio
@respx.mock
async def test_fear_greed_client_no_data():
    """Test Fear & Greed client with no data."""
    mock_response = {
        "name": "Fear and Greed Index",
        "data": []
    }
    
    respx.get("https://api.alternative.me/fng").mock(
        return_value=respx.MockResponse(200, json=mock_response)
    )
    
    client = FearGreedClient()
    index = await client.get_index()
    
    assert index is None
    
    await client.close()

