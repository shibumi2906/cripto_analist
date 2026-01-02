"""Extended Risk Analysis Service with all data sources."""

import uuid
from typing import Optional

from app.core.analytics.risk_engine_v2 import RiskEngineV2, RiskReportV2, UserProfile
from app.core.analytics.indicators import (
    calculate_atr, calculate_ma, calculate_volume_anomaly,
    calculate_momentum_spike, calculate_tf_conflict, calculate_trend_instability
)
from app.core.sources.binance_client import BinanceClient
from app.core.sources.coingecko_client import CoinGeckoClient
from app.core.sources.fear_greed_client import FearGreedClient
from app.core.sources.cryptopanic_client import CryptoPanicClient
from app.core.sources.coinglass_client import CoinGlassClient
from app.core.sources.geckoterminal_client import GeckoTerminalClient
from app.core.sources.fred_client import FREDClient
from app.core.llm.client import LLMClient
from app.utils.logging_config import get_logger, set_request_id

service_logger = get_logger("service.risk_analysis_v2")


class RiskAnalysisServiceV2:
    """Extended service for complete risk analysis with all data sources."""
    
    def __init__(
        self,
        binance_client: BinanceClient,
        coingecko_client: CoinGeckoClient,
        fear_greed_client: FearGreedClient,
        cryptopanic_client: CryptoPanicClient,
        coinglass_client: CoinGlassClient,
        geckoterminal_client: GeckoTerminalClient,
        fred_client: FREDClient,
        llm_client: LLMClient
    ):
        """
        Initialize extended service.
        
        Args:
            binance_client: Binance API client
            coingecko_client: CoinGecko API client
            fear_greed_client: Fear & Greed Index client
            cryptopanic_client: CryptoPanic API client
            coinglass_client: CoinGlass API client
            geckoterminal_client: GeckoTerminal API client
            fred_client: FRED API client
            llm_client: LLM client for interpretation
        """
        self.binance_client = binance_client
        self.coingecko_client = coingecko_client
        self.fear_greed_client = fear_greed_client
        self.cryptopanic_client = cryptopanic_client
        self.coinglass_client = coinglass_client
        self.geckoterminal_client = geckoterminal_client
        self.fred_client = fred_client
        self.llm_client = llm_client
    
    async def analyze(
        self,
        symbol: str,
        user_mode: str,
        coin_id: Optional[str] = None,  # CoinGecko coin ID
        network: Optional[str] = None,  # For GeckoTerminal
        token_address: Optional[str] = None  # For GeckoTerminal
    ) -> tuple[RiskReportV2, str]:
        """
        Perform complete risk analysis with all data sources.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            user_mode: User mode ('IN_POSITION' or 'THINKING_TO_BUY')
            coin_id: CoinGecko coin ID (e.g., 'bitcoin') - optional
            network: Network for GeckoTerminal (e.g., 'eth') - optional
            token_address: Token address for GeckoTerminal - optional
        
        Returns:
            Tuple of (RiskReportV2, LLM interpretation)
        """
        # Set request ID for logging
        request_id = str(uuid.uuid4())
        set_request_id(request_id)
        
        profile = UserProfile.IN_POSITION if user_mode == "IN_POSITION" else UserProfile.THINKING_TO_BUY
        
        service_logger.info(
            f"Starting extended risk analysis: {symbol}, profile: {profile.value}",
            extra={"request_id": request_id, "symbol": symbol, "profile": profile.value}
        )
        
        try:
            # ====================================================================
            # 1. BINANCE DATA (OHLCV)
            # ====================================================================
            service_logger.debug(f"[Binance] Fetching market data for {symbol}")
            klines_1h = await self.binance_client.get_klines(symbol, interval="1h", limit=100)
            klines_4h = await self.binance_client.get_klines(symbol, interval="4h", limit=50)
            current_price = await self.binance_client.get_ticker_price(symbol)
            
            if len(klines_1h) < 50:
                raise ValueError(f"Insufficient data for {symbol}: need at least 50 candles")
            
            # Extract OHLCV data
            high_prices = [float(k[2]) for k in klines_1h]
            low_prices = [float(k[3]) for k in klines_1h]
            close_prices_1h = [float(k[4]) for k in klines_1h]
            close_prices_4h = [float(k[4]) for k in klines_4h]
            volumes = [float(k[5]) for k in klines_1h]
            
            service_logger.debug(
                f"[Binance] Data retrieved: {len(klines_1h)} 1h candles, price: {current_price}",
                extra={"candles_count": len(klines_1h), "price": current_price}
            )
            
            # Calculate indicators
            service_logger.debug(f"[Indicators] Calculating technical indicators")
            atr = calculate_atr(high_prices, low_prices, close_prices_1h, period=14)
            atr_percent = (atr / current_price) * 100
            
            momentum_spike = calculate_momentum_spike(close_prices_1h, period=10)
            
            ma20 = calculate_ma(close_prices_1h, period=20)
            ma50 = calculate_ma(close_prices_1h, period=50)
            
            current_volume = volumes[-1]
            volume_ratio = calculate_volume_anomaly(current_volume, volumes, lookback_period=24)
            
            # Timeframe conflict
            tf_conflict = calculate_tf_conflict(close_prices_1h, close_prices_4h, 20, 50)
            
            # Trend instability
            trend_instability = calculate_trend_instability(close_prices_1h, ma20, ma50)
            
            service_logger.debug(
                f"[Indicators] Calculated: ATR%={atr_percent:.2f}, momentum={momentum_spike:.2f}, "
                f"volume_ratio={volume_ratio:.2f}, tf_conflict={tf_conflict:.2f}",
                extra={
                    "atr_percent": atr_percent,
                    "momentum_spike": momentum_spike,
                    "volume_ratio": volume_ratio,
                    "tf_conflict": tf_conflict
                }
            )
            
            # ====================================================================
            # 2. DERIVATIVES DATA (CoinGlass)
            # ====================================================================
            service_logger.debug(f"[CoinGlass] Fetching derivatives data for {symbol}")
            base_symbol = symbol.replace("USDT", "").replace("USD", "")
            
            funding_data = await self.coinglass_client.get_funding_rate(base_symbol)
            oi_data = await self.coinglass_client.get_open_interest(base_symbol)
            ls_data = await self.coinglass_client.get_long_short_ratio(base_symbol)
            
            funding_rate = None
            if funding_data and "fundingRate" in funding_data:
                funding_rate = float(funding_data["fundingRate"]) * 100  # Convert to percentage
            
            oi_change = None
            if oi_data and "change24h" in oi_data:
                oi_change = float(oi_data["change24h"])
            
            long_short_ratio = None
            if ls_data and "longShortRatio" in ls_data:
                long_short_ratio = float(ls_data["longShortRatio"])
            
            service_logger.debug(
                f"[CoinGlass] Derivatives: funding={funding_rate}, OI_change={oi_change}, L/S={long_short_ratio}",
                extra={
                    "funding_rate": funding_rate,
                    "oi_change": oi_change,
                    "long_short_ratio": long_short_ratio
                }
            )
            
            # ====================================================================
            # 3. EVENT RISK (CryptoPanic)
            # ====================================================================
            service_logger.debug(f"[CryptoPanic] Fetching news and events for {symbol}")
            risk_events = await self.cryptopanic_client.get_risk_events(symbol=base_symbol)
            
            high_severity_events = risk_events.get("high_severity_count", 0)
            mention_spike = risk_events.get("mention_spike", False)
            
            service_logger.debug(
                f"[CryptoPanic] Events: {high_severity_events} high-severity, spike: {mention_spike}",
                extra={
                    "high_severity_count": high_severity_events,
                    "mention_spike": mention_spike,
                    "risk_keywords": risk_events.get("risk_keywords", [])
                }
            )
            
            # ====================================================================
            # 4. SENTIMENT (Fear & Greed)
            # ====================================================================
            service_logger.debug(f"[Fear&Greed] Fetching sentiment index")
            fear_greed_index = await self.fear_greed_client.get_index()
            
            service_logger.debug(
                f"[Fear&Greed] Index: {fear_greed_index}",
                extra={"fear_greed_index": fear_greed_index}
            )
            
            # ====================================================================
            # 5. CROSS-CHECK (CoinGecko vs Binance)
            # ====================================================================
            price_divergence = None
            if coin_id:
                service_logger.debug(f"[CoinGecko] Cross-checking price for {coin_id}")
                cg_price = await self.coingecko_client.get_price(coin_id)
                
                if cg_price and current_price:
                    divergence = ((current_price - cg_price) / cg_price) * 100
                    price_divergence = divergence
                    
                    service_logger.debug(
                        f"[CoinGecko] Price divergence: {divergence:.2f}%",
                        extra={"binance_price": current_price, "coingecko_price": cg_price, "divergence": divergence}
                    )
            
            # ====================================================================
            # 6. DEX LIQUIDITY (GeckoTerminal)
            # ====================================================================
            dex_liquidity = None
            volume_spike = None
            if network and token_address:
                service_logger.debug(f"[GeckoTerminal] Fetching DEX liquidity for {network}/{token_address}")
                liquidity_metrics = await self.geckoterminal_client.get_liquidity_metrics(network, token_address)
                
                if liquidity_metrics:
                    dex_liquidity = liquidity_metrics.get("total_liquidity")
                    volume_spike = liquidity_metrics.get("volume_spike")
                    
                    service_logger.debug(
                        f"[GeckoTerminal] Liquidity: ${dex_liquidity:.2f}, volume_spike: {volume_spike}",
                        extra={
                            "dex_liquidity": dex_liquidity,
                            "volume_spike": volume_spike,
                            "pools_count": liquidity_metrics.get("pools_count", 0)
                        }
                    )
            
            # ====================================================================
            # 7. MACRO CONDITIONS (FRED)
            # ====================================================================
            service_logger.debug(f"[FRED] Fetching macro conditions")
            macro_conditions = await self.fred_client.get_liquidity_conditions()
            
            tight_liquidity = None
            if macro_conditions:
                tight_liquidity = macro_conditions.get("tight_liquidity", False)
                
                service_logger.debug(
                    f"[FRED] Macro: tight_liquidity={tight_liquidity}",
                    extra={"fed_funds_rate": macro_conditions.get("fed_funds_rate"), "tight_liquidity": tight_liquidity}
                )
            
            # ====================================================================
            # 8. CALCULATE RISK SCORE
            # ====================================================================
            service_logger.info(f"[RiskEngine] Calculating risk score with profile {profile.value}")
            
            risk_report = RiskEngineV2.calculate_risk_score(
                symbol=symbol,
                profile=profile,
                current_price=current_price,
                atr_percent=atr_percent,
                momentum_spike=momentum_spike,
                volume_ratio=volume_ratio,
                tf_conflict=tf_conflict,
                trend_instability=trend_instability,
                funding_rate=funding_rate,
                oi_change=oi_change,
                long_short_ratio=long_short_ratio,
                high_severity_events=high_severity_events,
                mention_spike=mention_spike,
                fear_greed_index=fear_greed_index,
                price_divergence=price_divergence,
                dex_liquidity=dex_liquidity,
                volume_spike=volume_spike,
                tight_liquidity=tight_liquidity
            )
            
            service_logger.info(
                f"[RiskEngine] Risk score calculated: {risk_report.risk_score:.2f}/100 for {symbol}",
                extra={
                    "risk_score": risk_report.risk_score,
                    "profile": profile.value,
                    "component_scores": {
                        "volatility_impulse": risk_report.volatility_impulse_score,
                        "volume_anomaly": risk_report.volume_anomaly_score,
                        "trend": risk_report.trend_instability_score,
                        "derivatives": risk_report.derivatives_score,
                        "event_risk": risk_report.event_risk_score,
                        "sentiment": risk_report.sentiment_score,
                        "cross_check": risk_report.cross_check_score,
                        "dex_liquidity": risk_report.dex_liquidity_score,
                        "macro": risk_report.macro_score
                    }
                }
            )
            
            # ====================================================================
            # 9. LLM INTERPRETATION
            # ====================================================================
            service_logger.debug(f"[LLM] Requesting interpretation for {symbol}")
            llm_interpretation = await self.llm_client.interpret_risk_report(
                risk_report,  # Will need adapter for V2
                user_mode
            )
            
            service_logger.info(
                f"[Complete] Risk analysis completed for {symbol}",
                extra={"risk_score": risk_report.risk_score, "profile": profile.value}
            )
            
            return risk_report, llm_interpretation
            
        except Exception as e:
            service_logger.error(
                f"[Error] Risk analysis failed for {symbol}",
                exc_info=True,
                extra={"symbol": symbol, "profile": profile.value, "error": str(e)}
            )
            raise

