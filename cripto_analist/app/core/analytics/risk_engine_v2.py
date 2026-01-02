"""Risk Score Engine V2 - Extended with multiple data sources and profile-based weights."""

from typing import List, Optional, Dict
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class UserProfile(str, Enum):
    """User profile types."""
    IN_POSITION = "IN_POSITION"  # Profile A: Focus on liquidation/impulse risks
    THINKING_TO_BUY = "THINKING_TO_BUY"  # Profile B: Focus on FOMO/overheating


class RiskReportV2(BaseModel):
    """Extended risk report with all data sources."""
    
    risk_score: float = Field(ge=0, le=100, description="Overall risk score (0-100)")
    
    # Component scores (Profile A weights)
    volatility_impulse_score: float = Field(ge=0, le=100, description="Volatility & impulse (22)")
    volume_anomaly_score: float = Field(ge=0, le=100, description="Volume anomaly (10)")
    trend_instability_score: float = Field(ge=0, le=100, description="Trend instability (10)")
    derivatives_score: float = Field(ge=0, le=100, description="Derivatives/overheating (26)")
    event_risk_score: float = Field(ge=0, le=100, description="Event risk (16)")
    sentiment_score: float = Field(ge=0, le=100, description="Sentiment (8)")
    cross_check_score: float = Field(ge=0, le=100, description="Cross-check (4)")
    dex_liquidity_score: float = Field(ge=0, le=100, description="DEX liquidity (3)")
    macro_score: float = Field(ge=0, le=100, description="Macro conditions (1)")
    
    # Raw metrics
    atr_percent: float = Field(description="ATR as percentage")
    momentum_spike: float = Field(description="Momentum spike value")
    volume_ratio: float = Field(description="Volume ratio")
    tf_conflict: float = Field(description="Timeframe conflict")
    trend_instability: float = Field(description="Trend instability")
    funding_rate: Optional[float] = Field(None, description="Funding rate")
    open_interest_change: Optional[float] = Field(None, description="OI change %")
    long_short_ratio: Optional[float] = Field(None, description="Long/short ratio")
    high_severity_events: int = Field(0, description="High-severity events count")
    mention_spike: bool = Field(False, description="Mention spike detected")
    fear_greed_index: Optional[int] = Field(None, description="Fear & Greed Index")
    price_divergence: Optional[float] = Field(None, description="Price divergence %")
    dex_liquidity: Optional[float] = Field(None, description="DEX liquidity USD")
    tight_liquidity: Optional[bool] = Field(None, description="Tight liquidity flag")
    
    # Metadata
    symbol: str = Field(description="Trading pair symbol")
    profile: UserProfile = Field(description="User profile")
    current_price: float = Field(gt=0, description="Current price")
    timestamp: int = Field(description="Unix timestamp")
    
    @field_validator('risk_score')
    @classmethod
    def validate_score_range(cls, v: float) -> float:
        """Ensure score is in valid range."""
        if not 0 <= v <= 100:
            raise ValueError(f"Score must be between 0 and 100, got {v}")
        return round(v, 2)


class RiskEngineV2:
    """Extended risk calculation engine with profile-based weights."""
    
    # Profile A: "IN_POSITION" weights (total = 100)
    PROFILE_A_WEIGHTS = {
        "volatility_impulse": 22,  # ATR% (14) + momentum (8)
        "volume_anomaly": 10,
        "trend_instability": 10,  # TF conflict (6) + MA crossings (4)
        "derivatives": 26,  # Funding (10) + OI (10) + L/S (6)
        "event_risk": 16,  # High-severity (12) + mentions (4)
        "sentiment": 8,
        "cross_check": 4,
        "dex_liquidity": 3,
        "macro": 1
    }
    
    # Profile B: "THINKING_TO_BUY" weights (total = 100)
    PROFILE_B_WEIGHTS = {
        "volatility_impulse": 16,  # ATR% (10) + momentum (6)
        "volume_anomaly": 8,
        "trend_confirmation": 18,  # Trend (10) + TF conflict (8)
        "derivatives": 18,  # Funding (8) + OI (6) + L/S (4)
        "event_risk": 20,  # High-severity (14) + mentions (6)
        "sentiment": 12,
        "cross_check": 5,
        "dex_liquidity": 2,
        "macro": 1
    }
    
    @staticmethod
    def _calculate_atr_score(atr_percent: float) -> float:
        """Calculate ATR-based volatility score (0-100)."""
        if atr_percent >= 5.0:
            return 100.0
        if atr_percent <= 1.0:
            return 0.0
        return min(100.0, ((atr_percent - 1.0) / 4.0) * 100.0)
    
    @staticmethod
    def _calculate_momentum_score(momentum_spike: float) -> float:
        """Calculate momentum spike score (0-100)."""
        # Extreme momentum (>5% or <-5%) = high risk
        abs_momentum = abs(momentum_spike)
        if abs_momentum >= 5.0:
            return 100.0
        if abs_momentum <= 1.0:
            return 0.0
        return min(100.0, (abs_momentum / 5.0) * 100.0)
    
    @staticmethod
    def _calculate_volume_anomaly_score(volume_ratio: float) -> float:
        """Calculate volume anomaly score (0-100)."""
        if volume_ratio >= 3.0 or volume_ratio <= 0.3:
            return 100.0
        if 0.5 <= volume_ratio <= 2.0:
            return 20.0
        if volume_ratio < 0.5:
            return ((0.5 - volume_ratio) / 0.2) * 80.0 + 20.0
        else:
            return ((volume_ratio - 2.0) / 1.0) * 80.0 + 20.0
    
    @staticmethod
    def _calculate_tf_conflict_score(tf_conflict: float) -> float:
        """Calculate timeframe conflict score (0-100)."""
        return min(100.0, tf_conflict)
    
    @staticmethod
    def _calculate_trend_instability_score(instability: float) -> float:
        """Calculate trend instability score (0-100)."""
        return min(100.0, instability)
    
    @staticmethod
    def _calculate_trend_confirmation_score(
        price_vs_ma20: float,
        price_vs_ma50: float,
        tf_conflict: float
    ) -> float:
        """Calculate trend confirmation score for Profile B (0-100)."""
        # Strong trend on higher TF = lower risk
        # Conflict = higher risk
        ma50_deviation = abs(price_vs_ma50 - 100.0)
        
        # If strong trend on higher TF (>5% deviation) and low conflict = low risk
        if ma50_deviation > 5.0 and tf_conflict < 20.0:
            return 20.0
        
        # High conflict or weak trend = high risk
        conflict_penalty = tf_conflict * 0.5
        trend_penalty = max(0, 10.0 - ma50_deviation) * 5.0
        
        return min(100.0, conflict_penalty + trend_penalty)
    
    @staticmethod
    def _calculate_funding_rate_score(funding_rate: Optional[float]) -> float:
        """Calculate funding rate extremum score (0-100)."""
        if funding_rate is None:
            return 50.0  # Neutral if no data
        
        # Extreme funding (>0.1% or <-0.1%) = high risk
        abs_funding = abs(funding_rate)
        if abs_funding >= 0.1:
            return 100.0
        if abs_funding <= 0.01:
            return 20.0
        return min(100.0, (abs_funding / 0.1) * 80.0 + 20.0)
    
    @staticmethod
    def _calculate_oi_spike_score(oi_change: Optional[float]) -> float:
        """Calculate open interest spike score (0-100)."""
        if oi_change is None:
            return 50.0
        
        # Large OI change (>20% or <-20%) = high risk
        abs_change = abs(oi_change)
        if abs_change >= 20.0:
            return 100.0
        if abs_change <= 5.0:
            return 20.0
        return min(100.0, ((abs_change - 5.0) / 15.0) * 80.0 + 20.0)
    
    @staticmethod
    def _calculate_long_short_score(long_short_ratio: Optional[float]) -> float:
        """Calculate long/short imbalance score (0-100)."""
        if long_short_ratio is None:
            return 50.0
        
        # Extreme imbalance (>70% long or <30% long) = high risk
        if long_short_ratio >= 0.7 or long_short_ratio <= 0.3:
            return 100.0
        if 0.4 <= long_short_ratio <= 0.6:
            return 20.0
        
        # Interpolation
        if long_short_ratio > 0.6:
            return ((long_short_ratio - 0.6) / 0.1) * 80.0 + 20.0
        else:
            return ((0.4 - long_short_ratio) / 0.1) * 80.0 + 20.0
    
    @staticmethod
    def _calculate_event_risk_score(
        high_severity_count: int,
        mention_spike: bool
    ) -> float:
        """Calculate event risk score (0-100)."""
        # High-severity events
        severity_score = min(100.0, high_severity_count * 25.0)  # 4+ events = 100
        
        # Mention spike
        spike_score = 100.0 if mention_spike else 0.0
        
        # Combined (weighted: 75% severity, 25% spike)
        return (severity_score * 0.75) + (spike_score * 0.25)
    
    @staticmethod
    def _calculate_sentiment_score(fear_greed_index: Optional[int]) -> float:
        """Calculate sentiment extremum score (0-100)."""
        if fear_greed_index is None:
            return 50.0
        
        # Extreme fear (0-25) or extreme greed (75-100) = high risk
        if fear_greed_index <= 25:
            return 100.0 - (fear_greed_index / 25.0) * 20.0  # 80-100
        if fear_greed_index >= 75:
            return ((fear_greed_index - 75) / 25.0) * 20.0 + 80.0  # 80-100
        
        # Neutral zone
        distance_from_50 = abs(fear_greed_index - 50)
        return 50.0 - (distance_from_50 / 25.0) * 30.0  # 20-50
    
    @staticmethod
    def _calculate_cross_check_score(price_divergence: Optional[float]) -> float:
        """Calculate cross-check score (0-100)."""
        if price_divergence is None:
            return 50.0
        
        # Large divergence (>5%) = high risk
        abs_divergence = abs(price_divergence)
        if abs_divergence >= 5.0:
            return 100.0
        if abs_divergence <= 1.0:
            return 20.0
        return min(100.0, ((abs_divergence - 1.0) / 4.0) * 80.0 + 20.0)
    
    @staticmethod
    def _calculate_dex_liquidity_score(
        dex_liquidity: Optional[float],
        volume_spike: Optional[bool]
    ) -> float:
        """Calculate DEX liquidity score (0-100)."""
        if dex_liquidity is None:
            return 50.0
        
        # Low liquidity (<$100k) or volume spike = high risk
        if dex_liquidity < 100000:
            return 100.0
        if volume_spike:
            return 80.0
        if dex_liquidity < 500000:
            return 60.0
        
        return 20.0
    
    @staticmethod
    def _calculate_macro_score(tight_liquidity: Optional[bool]) -> float:
        """Calculate macro conditions score (0-100)."""
        if tight_liquidity is None:
            return 50.0
        return 100.0 if tight_liquidity else 0.0
    
    @classmethod
    def calculate_risk_score(
        cls,
        symbol: str,
        profile: UserProfile,
        current_price: float,
        # Binance data
        atr_percent: float,
        momentum_spike: float,
        volume_ratio: float,
        tf_conflict: float,
        trend_instability: float,
        # Derivatives data
        funding_rate: Optional[float] = None,
        oi_change: Optional[float] = None,
        long_short_ratio: Optional[float] = None,
        # Event data
        high_severity_events: int = 0,
        mention_spike: bool = False,
        # Sentiment
        fear_greed_index: Optional[int] = None,
        # Cross-check
        price_divergence: Optional[float] = None,
        # DEX
        dex_liquidity: Optional[float] = None,
        volume_spike: Optional[bool] = None,
        # Macro
        tight_liquidity: Optional[bool] = None,
        timestamp: Optional[int] = None
    ) -> RiskReportV2:
        """
        Calculate comprehensive risk score with profile-based weights.
        
        Args:
            symbol: Trading pair symbol
            profile: User profile (IN_POSITION or THINKING_TO_BUY)
            current_price: Current price
            ... (all metric parameters)
        
        Returns:
            RiskReportV2 with calculated scores
        """
        import time
        
        if timestamp is None:
            timestamp = int(time.time())
        
        # Calculate component scores
        atr_score = cls._calculate_atr_score(atr_percent)
        momentum_score = cls._calculate_momentum_score(momentum_spike)
        volatility_impulse_score = (atr_score * 0.636) + (momentum_score * 0.364)  # 14:8 ratio
        
        volume_anomaly_score = cls._calculate_volume_anomaly_score(volume_ratio)
        
        tf_conflict_score = cls._calculate_tf_conflict_score(tf_conflict)
        trend_instability_score = cls._calculate_trend_instability_score(trend_instability)
        trend_confirmation_score = cls._calculate_trend_confirmation_score(
            100.0, 100.0, tf_conflict  # Simplified, would need actual MA values
        )
        
        funding_score = cls._calculate_funding_rate_score(funding_rate)
        oi_score = cls._calculate_oi_spike_score(oi_change)
        ls_score = cls._calculate_long_short_score(long_short_ratio)
        derivatives_score = (funding_score * 0.385) + (oi_score * 0.385) + (ls_score * 0.230)  # 10:10:6
        
        event_risk_score = cls._calculate_event_risk_score(high_severity_events, mention_spike)
        sentiment_score = cls._calculate_sentiment_score(fear_greed_index)
        cross_check_score = cls._calculate_cross_check_score(price_divergence)
        dex_liquidity_score = cls._calculate_dex_liquidity_score(dex_liquidity, volume_spike)
        macro_score = cls._calculate_macro_score(tight_liquidity)
        
        # Apply profile-based weights
        if profile == UserProfile.IN_POSITION:
            weights = cls.PROFILE_A_WEIGHTS
            trend_component = (tf_conflict_score * 0.6) + (trend_instability_score * 0.4)  # 6:4
        else:  # THINKING_TO_BUY
            weights = cls.PROFILE_B_WEIGHTS
            trend_component = trend_confirmation_score
        
        # Calculate weighted risk score
        if profile == UserProfile.IN_POSITION:
            trend_weight = weights["trend_instability"]
        else:
            trend_weight = weights["trend_confirmation"]
        
        risk_score = (
            volatility_impulse_score * (weights["volatility_impulse"] / 100.0) +
            volume_anomaly_score * (weights["volume_anomaly"] / 100.0) +
            trend_component * (trend_weight / 100.0) +
            derivatives_score * (weights["derivatives"] / 100.0) +
            event_risk_score * (weights["event_risk"] / 100.0) +
            sentiment_score * (weights["sentiment"] / 100.0) +
            cross_check_score * (weights["cross_check"] / 100.0) +
            dex_liquidity_score * (weights["dex_liquidity"] / 100.0) +
            macro_score * (weights["macro"] / 100.0)
        )
        
        return RiskReportV2(
            risk_score=risk_score,
            volatility_impulse_score=volatility_impulse_score,
            volume_anomaly_score=volume_anomaly_score,
            trend_instability_score=trend_instability_score if profile == UserProfile.IN_POSITION else trend_confirmation_score,
            derivatives_score=derivatives_score,
            event_risk_score=event_risk_score,
            sentiment_score=sentiment_score,
            cross_check_score=cross_check_score,
            dex_liquidity_score=dex_liquidity_score,
            macro_score=macro_score,
            atr_percent=round(atr_percent, 4),
            momentum_spike=round(momentum_spike, 4),
            volume_ratio=round(volume_ratio, 4),
            tf_conflict=round(tf_conflict, 2),
            trend_instability=round(trend_instability, 2),
            funding_rate=round(funding_rate, 6) if funding_rate else None,
            open_interest_change=round(oi_change, 2) if oi_change else None,
            long_short_ratio=round(long_short_ratio, 4) if long_short_ratio else None,
            high_severity_events=high_severity_events,
            mention_spike=mention_spike,
            fear_greed_index=fear_greed_index,
            price_divergence=round(price_divergence, 4) if price_divergence else None,
            dex_liquidity=round(dex_liquidity, 2) if dex_liquidity else None,
            tight_liquidity=tight_liquidity,
            symbol=symbol,
            profile=profile,
            current_price=current_price,
            timestamp=timestamp
        )

