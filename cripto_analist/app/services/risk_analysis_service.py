"""Service for orchestrating risk analysis (DC + LLM)."""

import uuid
from typing import Optional

from app.core.analytics.risk_engine import RiskEngine, RiskReport
from app.core.analytics.indicators import calculate_atr, calculate_ma, calculate_volume_anomaly
from app.core.sources.binance_client import BinanceClient
from app.core.sources.fear_greed_client import FearGreedClient
from app.core.llm.client import LLMClient
from app.utils.logging_config import get_logger, set_request_id

service_logger = get_logger("service.risk_analysis")


class RiskAnalysisService:
    """Service for complete risk analysis workflow."""
    
    def __init__(
        self,
        binance_client: BinanceClient,
        fear_greed_client: FearGreedClient,
        llm_client: LLMClient
    ):
        """
        Initialize service.
        
        Args:
            binance_client: Binance API client
            fear_greed_client: Fear & Greed Index client
            llm_client: LLM client for interpretation
        """
        self.binance_client = binance_client
        self.fear_greed_client = fear_greed_client
        self.llm_client = llm_client
    
    async def analyze(
        self,
        symbol: str,
        user_mode: str
    ) -> tuple[RiskReport, str]:
        """
        Perform complete risk analysis.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            user_mode: User mode ('IN_POSITION' or 'THINKING_TO_BUY')
        
        Returns:
            Tuple of (RiskReport, LLM interpretation)
        """
        # Set request ID for logging
        request_id = str(uuid.uuid4())
        set_request_id(request_id)
        
        service_logger.info(f"Starting risk analysis: {symbol}, mode: {user_mode}")
        
        try:
            # Step 1: Fetch market data
            service_logger.debug(f"Fetching market data for {symbol}")
            klines = await self.binance_client.get_klines(symbol, interval="1h", limit=100)
            current_price = await self.binance_client.get_ticker_price(symbol)
            
            if len(klines) < 50:
                raise ValueError(f"Insufficient data for {symbol}: need at least 50 candles")
            
            # Step 2: Extract OHLCV data
            high_prices = [float(k[2]) for k in klines]
            low_prices = [float(k[3]) for k in klines]
            close_prices = [float(k[4]) for k in klines]
            volumes = [float(k[5]) for k in klines]
            
            # Step 3: Calculate indicators
            service_logger.debug(f"Calculating indicators for {symbol}")
            atr = calculate_atr(high_prices, low_prices, close_prices, period=14)
            atr_percent = (atr / current_price) * 100
            
            ma20 = calculate_ma(close_prices, period=20)
            ma50 = calculate_ma(close_prices, period=50)
            
            price_vs_ma20 = (current_price / ma20) * 100
            price_vs_ma50 = (current_price / ma50) * 100
            
            current_volume = volumes[-1]
            volume_ratio = calculate_volume_anomaly(current_volume, volumes, lookback_period=24)
            
            # Step 4: Fetch sentiment
            service_logger.debug(f"Fetching Fear & Greed Index")
            fear_greed_index = await self.fear_greed_client.get_index()
            
            # Step 5: Calculate risk score (Deterministic Core)
            service_logger.debug(f"Calculating risk score for {symbol}")
            risk_report = RiskEngine.calculate_risk_score(
                symbol=symbol,
                current_price=current_price,
                atr_percent=atr_percent,
                volume_ratio=volume_ratio,
                price_vs_ma20=price_vs_ma20,
                price_vs_ma50=price_vs_ma50,
                fear_greed_index=fear_greed_index
            )
            
            service_logger.info(
                f"Risk score calculated: {risk_report.risk_score}/100 for {symbol}"
            )
            
            # Step 6: LLM interpretation
            service_logger.debug(f"Requesting LLM interpretation for {symbol}")
            llm_interpretation = await self.llm_client.interpret_risk_report(
                risk_report,
                user_mode
            )
            
            service_logger.info(f"Risk analysis completed for {symbol}")
            
            return risk_report, llm_interpretation
            
        except Exception as e:
            service_logger.error(f"Risk analysis failed for {symbol}", exc_info=True)
            raise

