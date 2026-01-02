"""Integration tests for RiskAnalysisService."""

import pytest
import respx
from httpx import Response

from app.core.sources.binance_client import BinanceClient
from app.core.sources.fear_greed_client import FearGreedClient
from app.core.llm.client import LLMClient
from app.services.risk_analysis_service import RiskAnalysisService


@pytest.fixture
def mock_binance_klines():
    """Mock Binance klines data."""
    # Generate 100 candles with realistic data
    klines = []
    base_price = 50000.0
    for i in range(100):
        open_price = base_price + (i * 10)
        high_price = open_price + 500
        low_price = open_price - 500
        close_price = open_price + 200
        volume = 1000.0 + (i * 10)
        
        klines.append([
            int(1000000000000 + i * 3600000),  # timestamp
            str(open_price),
            str(high_price),
            str(low_price),
            str(close_price),
            str(volume),
            int(1000000000000 + i * 3600000 + 3600000),  # close time
            "0",  # quote asset volume
            "0",  # number of trades
            "0",  # taker buy base volume
            "0",  # taker buy quote volume
            "0"   # ignore
        ])
    return klines


@pytest.fixture
def mock_binance_price():
    """Mock Binance price response."""
    return {"symbol": "BTCUSDT", "price": "50000.0"}


@pytest.fixture
def mock_fear_greed():
    """Mock Fear & Greed Index response."""
    return {
        "name": "Fear and Greed Index",
        "data": [
            {
                "value": "50",
                "value_classification": "Neutral",
                "timestamp": "1234567890",
                "time_until_update": None
            }
        ],
        "metadata": {
            "error": None
        }
    }


@pytest.mark.asyncio
@respx.mock
async def test_risk_analysis_service_full_flow(
    mock_binance_klines,
    mock_binance_price,
    mock_fear_greed
):
    """Test complete risk analysis service flow."""
    # Mock Binance API
    respx.get("https://api.binance.com/api/v3/klines").mock(
        return_value=Response(200, json=mock_binance_klines)
    )
    respx.get("https://api.binance.com/api/v3/ticker/price").mock(
        return_value=Response(200, json=mock_binance_price)
    )
    
    # Mock Fear & Greed API
    respx.get("https://api.alternative.me/fng").mock(
        return_value=Response(200, json=mock_fear_greed)
    )
    
    # Mock OpenAI API (simplified - in real test you'd use proper mocking)
    # For now, we'll test that the service calls it correctly
    
    # Initialize clients
    binance_client = BinanceClient()
    fear_greed_client = FearGreedClient()
    
    # Note: LLM client would need proper mocking with openai library
    # For integration test, we can skip LLM or use a mock
    class MockLLMClient:
        async def interpret_risk_report(self, risk_report, user_mode):
            return "Mock LLM interpretation"
    
    llm_client = MockLLMClient()
    
    # Initialize service
    service = RiskAnalysisService(
        binance_client=binance_client,
        fear_greed_client=fear_greed_client,
        llm_client=llm_client
    )
    
    # Perform analysis
    risk_report, interpretation = await service.analyze("BTCUSDT", "THINKING_TO_BUY")
    
    # Assertions
    assert risk_report is not None
    assert risk_report.symbol == "BTCUSDT"
    assert 0 <= risk_report.risk_score <= 100
    assert interpretation is not None
    
    # Cleanup
    await binance_client.close()
    await fear_greed_client.close()


@pytest.mark.asyncio
@respx.mock
async def test_risk_analysis_service_insufficient_data():
    """Test service with insufficient data."""
    # Mock Binance API with insufficient data
    respx.get("https://api.binance.com/api/v3/klines").mock(
        return_value=Response(200, json=[[0, "50000", "51000", "49000", "50500", "1000"] * 10])
    )
    respx.get("https://api.binance.com/api/v3/ticker/price").mock(
        return_value=Response(200, json={"symbol": "BTCUSDT", "price": "50000.0"})
    )
    
    binance_client = BinanceClient()
    fear_greed_client = FearGreedClient()
    
    class MockLLMClient:
        async def interpret_risk_report(self, risk_report, user_mode):
            return "Mock"
    
    service = RiskAnalysisService(
        binance_client=binance_client,
        fear_greed_client=fear_greed_client,
        llm_client=MockLLMClient()
    )
    
    # Should raise ValueError for insufficient data
    with pytest.raises(ValueError, match="Insufficient data"):
        await service.analyze("BTCUSDT", "THINKING_TO_BUY")
    
    await binance_client.close()
    await fear_greed_client.close()

