"""Risk Score Engine - Deterministic Core for risk calculations."""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class RiskReport(BaseModel):
    """Validated risk report output from Deterministic Core."""
    
    risk_score: float = Field(ge=0, le=100, description="Overall risk score (0-100)")
    volatility_score: float = Field(ge=0, le=100, description="Volatility component (0-100)")
    volume_anomaly_score: float = Field(ge=0, le=100, description="Volume anomaly component (0-100)")
    trend_score: float = Field(ge=0, le=100, description="Trend component (0-100)")
    sentiment_score: float = Field(ge=0, le=100, description="Sentiment component (0-100)")
    
    # Raw metrics
    atr_percent: float = Field(description="ATR as percentage of current price")
    volume_ratio: float = Field(description="Current volume / average volume")
    price_vs_ma20: float = Field(description="Price position relative to MA20 (%)")
    price_vs_ma50: float = Field(description="Price position relative to MA50 (%)")
    fear_greed_index: Optional[int] = Field(None, description="Fear & Greed Index (0-100)")
    
    # Metadata
    symbol: str = Field(description="Trading pair symbol")
    current_price: float = Field(gt=0, description="Current price")
    timestamp: int = Field(description="Unix timestamp of analysis")
    
    @field_validator('risk_score', 'volatility_score', 'volume_anomaly_score', 
                     'trend_score', 'sentiment_score')
    @classmethod
    def validate_score_range(cls, v: float) -> float:
        """Ensure scores are in valid range."""
        if not 0 <= v <= 100:
            raise ValueError(f"Score must be between 0 and 100, got {v}")
        return round(v, 2)


class RiskEngine:
    """Deterministic risk calculation engine."""
    
    # Weight configuration for risk components
    VOLATILITY_WEIGHT = 0.35
    VOLUME_WEIGHT = 0.20
    TREND_WEIGHT = 0.30
    SENTIMENT_WEIGHT = 0.15
    
    @staticmethod
    def _calculate_volatility_score(atr_percent: float) -> float:
        """
        Calculate volatility score (0-100).
        Higher ATR% = higher risk score.
        """
        # ATR% > 5% = high risk (100), < 1% = low risk (0)
        if atr_percent >= 5.0:
            return 100.0
        if atr_percent <= 1.0:
            return 0.0
        
        # Linear interpolation between 1% and 5%
        return min(100.0, ((atr_percent - 1.0) / 4.0) * 100.0)
    
    @staticmethod
    def _calculate_volume_anomaly_score(volume_ratio: float) -> float:
        """
        Calculate volume anomaly score (0-100).
        Extreme volume (too high or too low) = higher risk.
        """
        # Normal volume ratio is around 1.0
        # Ratio > 3.0 or < 0.3 = high risk
        if volume_ratio >= 3.0:
            return 100.0
        if volume_ratio <= 0.3:
            return 100.0
        
        # Between 0.5 and 2.0 is considered normal (low risk)
        if 0.5 <= volume_ratio <= 2.0:
            return 20.0
        
        # Linear interpolation for intermediate values
        if volume_ratio < 0.5:
            return ((0.5 - volume_ratio) / 0.2) * 80.0 + 20.0
        else:  # volume_ratio > 2.0
            return ((volume_ratio - 2.0) / 1.0) * 80.0 + 20.0
    
    @staticmethod
    def _calculate_trend_score(
        price_vs_ma20: float,
        price_vs_ma50: float
    ) -> float:
        """
        Calculate trend score (0-100).
        Price significantly above/below MAs = higher risk (potential reversal).
        """
        # Price > 10% above MA20 or < 10% below MA20 = high risk
        # Price > 20% above MA50 or < 20% below MA50 = high risk
        
        ma20_deviation = abs(price_vs_ma20 - 100.0)  # Deviation from 100%
        ma50_deviation = abs(price_vs_ma50 - 100.0)
        
        # Use maximum deviation
        max_deviation = max(ma20_deviation, ma50_deviation)
        
        if max_deviation >= 20.0:
            return 100.0
        if max_deviation <= 5.0:
            return 20.0
        
        # Linear interpolation
        return min(100.0, ((max_deviation - 5.0) / 15.0) * 80.0 + 20.0)
    
    @staticmethod
    def _calculate_sentiment_score(fear_greed_index: Optional[int]) -> float:
        """
        Calculate sentiment score (0-100).
        Extreme fear (0-25) or extreme greed (75-100) = higher risk.
        """
        if fear_greed_index is None:
            return 50.0  # Neutral if no data
        
        # Extreme fear (0-25) or extreme greed (75-100) = high risk
        if fear_greed_index <= 25:
            # More extreme fear = higher risk
            return 100.0 - (fear_greed_index / 25.0) * 20.0  # 80-100
        if fear_greed_index >= 75:
            # More extreme greed = higher risk
            return ((fear_greed_index - 75) / 25.0) * 20.0 + 80.0  # 80-100
        
        # Neutral zone (25-75) = lower risk
        # Closer to 50 = lower risk
        distance_from_50 = abs(fear_greed_index - 50)
        return 50.0 - (distance_from_50 / 25.0) * 30.0  # 20-50
    
    @classmethod
    def calculate_risk_score(
        cls,
        symbol: str,
        current_price: float,
        atr_percent: float,
        volume_ratio: float,
        price_vs_ma20: float,
        price_vs_ma50: float,
        fear_greed_index: Optional[int] = None,
        timestamp: Optional[int] = None
    ) -> RiskReport:
        """
        Calculate comprehensive risk score.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            current_price: Current price
            atr_percent: ATR as percentage of current price
            volume_ratio: Current volume / average volume
            price_vs_ma20: Price as percentage of MA20 (e.g., 105.0 = 5% above MA20)
            price_vs_ma50: Price as percentage of MA50
            fear_greed_index: Fear & Greed Index (0-100), optional
            timestamp: Unix timestamp, optional (uses current time if not provided)
        
        Returns:
            Validated RiskReport
        """
        import time
        
        if timestamp is None:
            timestamp = int(time.time())
        
        # Calculate component scores
        volatility_score = cls._calculate_volatility_score(atr_percent)
        volume_anomaly_score = cls._calculate_volume_anomaly_score(volume_ratio)
        trend_score = cls._calculate_trend_score(price_vs_ma20, price_vs_ma50)
        sentiment_score = cls._calculate_sentiment_score(fear_greed_index)
        
        # Calculate weighted overall risk score
        risk_score = (
            volatility_score * cls.VOLATILITY_WEIGHT +
            volume_anomaly_score * cls.VOLUME_WEIGHT +
            trend_score * cls.TREND_WEIGHT +
            sentiment_score * cls.SENTIMENT_WEIGHT
        )
        
        return RiskReport(
            risk_score=risk_score,
            volatility_score=volatility_score,
            volume_anomaly_score=volume_anomaly_score,
            trend_score=trend_score,
            sentiment_score=sentiment_score,
            atr_percent=round(atr_percent, 4),
            volume_ratio=round(volume_ratio, 4),
            price_vs_ma20=round(price_vs_ma20, 2),
            price_vs_ma50=round(price_vs_ma50, 2),
            fear_greed_index=fear_greed_index,
            symbol=symbol,
            current_price=current_price,
            timestamp=timestamp
        )

