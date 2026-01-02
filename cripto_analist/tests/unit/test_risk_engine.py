"""Unit tests for Risk Engine - 100% coverage required."""

import pytest
from app.core.analytics.risk_engine import RiskEngine, RiskReport


class TestVolatilityScore:
    """Tests for volatility score calculation."""
    
    def test_volatility_score_high(self):
        """Test volatility score with high ATR%."""
        score = RiskEngine._calculate_volatility_score(6.0)
        assert score == 100.0
    
    def test_volatility_score_low(self):
        """Test volatility score with low ATR%."""
        score = RiskEngine._calculate_volatility_score(0.5)
        assert score == 0.0
    
    def test_volatility_score_medium(self):
        """Test volatility score with medium ATR%."""
        score = RiskEngine._calculate_volatility_score(3.0)
        assert 0 < score < 100
        assert score == pytest.approx(50.0, abs=1.0)
    
    def test_volatility_score_boundary_high(self):
        """Test volatility score at upper boundary."""
        score = RiskEngine._calculate_volatility_score(5.0)
        assert score == 100.0
    
    def test_volatility_score_boundary_low(self):
        """Test volatility score at lower boundary."""
        score = RiskEngine._calculate_volatility_score(1.0)
        assert score == 0.0


class TestVolumeAnomalyScore:
    """Tests for volume anomaly score calculation."""
    
    def test_volume_anomaly_extreme_high(self):
        """Test volume anomaly score with extreme high volume."""
        score = RiskEngine._calculate_volume_anomaly_score(4.0)
        assert score == 100.0
    
    def test_volume_anomaly_extreme_low(self):
        """Test volume anomaly score with extreme low volume."""
        score = RiskEngine._calculate_volume_anomaly_score(0.2)
        assert score == 100.0
    
    def test_volume_anomaly_normal(self):
        """Test volume anomaly score with normal volume."""
        score = RiskEngine._calculate_volume_anomaly_score(1.0)
        assert score == 20.0
    
    def test_volume_anomaly_slightly_high(self):
        """Test volume anomaly score with slightly high volume."""
        score = RiskEngine._calculate_volume_anomaly_score(2.5)
        assert 20 < score < 100
    
    def test_volume_anomaly_slightly_low(self):
        """Test volume anomaly score with slightly low volume."""
        score = RiskEngine._calculate_volume_anomaly_score(0.4)
        assert 20 < score < 100


class TestTrendScore:
    """Tests for trend score calculation."""
    
    def test_trend_score_extreme_deviation(self):
        """Test trend score with extreme price deviation."""
        score = RiskEngine._calculate_trend_score(130.0, 125.0)  # 30% and 25% above
        assert score == 100.0
    
    def test_trend_score_low_deviation(self):
        """Test trend score with low price deviation."""
        score = RiskEngine._calculate_trend_score(102.0, 98.0)  # 2% and 2% deviation
        assert score == 20.0
    
    def test_trend_score_medium_deviation(self):
        """Test trend score with medium price deviation."""
        score = RiskEngine._calculate_trend_score(110.0, 105.0)  # 10% and 5% deviation
        assert 20 < score < 100
    
    def test_trend_score_below_ma(self):
        """Test trend score with price below MA."""
        score = RiskEngine._calculate_trend_score(90.0, 85.0)  # 10% and 15% below
        assert score > 20


class TestSentimentScore:
    """Tests for sentiment score calculation."""
    
    def test_sentiment_score_extreme_fear(self):
        """Test sentiment score with extreme fear."""
        score = RiskEngine._calculate_sentiment_score(10)
        assert 80 <= score <= 100
    
    def test_sentiment_score_extreme_greed(self):
        """Test sentiment score with extreme greed."""
        score = RiskEngine._calculate_sentiment_score(90)
        assert 80 <= score <= 100
    
    def test_sentiment_score_neutral(self):
        """Test sentiment score with neutral sentiment."""
        score = RiskEngine._calculate_sentiment_score(50)
        assert score == 50.0
    
    def test_sentiment_score_moderate_fear(self):
        """Test sentiment score with moderate fear."""
        score = RiskEngine._calculate_sentiment_score(30)
        assert 20 < score < 80
    
    def test_sentiment_score_moderate_greed(self):
        """Test sentiment score with moderate greed."""
        score = RiskEngine._calculate_sentiment_score(70)
        assert 20 < score < 80
    
    def test_sentiment_score_none(self):
        """Test sentiment score with None (no data)."""
        score = RiskEngine._calculate_sentiment_score(None)
        assert score == 50.0


class TestCalculateRiskScore:
    """Tests for overall risk score calculation."""
    
    def test_risk_score_high_risk_scenario(self):
        """Test risk score with all high-risk components."""
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=6.0,  # High volatility
            volume_ratio=4.0,  # Extreme volume
            price_vs_ma20=130.0,  # Extreme deviation
            price_vs_ma50=125.0,
            fear_greed_index=10  # Extreme fear
        )
        
        assert isinstance(report, RiskReport)
        assert report.risk_score >= 80
        assert report.volatility_score == 100.0
        assert report.volume_anomaly_score == 100.0
        assert report.trend_score == 100.0
        assert report.sentiment_score >= 80
    
    def test_risk_score_low_risk_scenario(self):
        """Test risk score with all low-risk components."""
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=0.5,  # Low volatility
            volume_ratio=1.0,  # Normal volume
            price_vs_ma20=101.0,  # Small deviation
            price_vs_ma50=99.0,
            fear_greed_index=50  # Neutral sentiment
        )
        
        assert isinstance(report, RiskReport)
        assert report.risk_score < 40
        assert report.volatility_score == 0.0
        assert report.volume_anomaly_score == 20.0
        assert report.trend_score == 20.0
        assert report.sentiment_score == 50.0
    
    def test_risk_score_mixed_scenario(self):
        """Test risk score with mixed components."""
        report = RiskEngine.calculate_risk_score(
            symbol="ETHUSDT",
            current_price=3000.0,
            atr_percent=2.5,  # Medium volatility
            volume_ratio=1.5,  # Slightly elevated volume
            price_vs_ma20=108.0,  # Moderate deviation
            price_vs_ma50=105.0,
            fear_greed_index=60  # Moderate greed
        )
        
        assert isinstance(report, RiskReport)
        assert 0 <= report.risk_score <= 100
        assert report.symbol == "ETHUSDT"
        assert report.current_price == 3000.0
    
    def test_risk_score_without_sentiment(self):
        """Test risk score calculation without sentiment data."""
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=3.0,
            volume_ratio=2.0,
            price_vs_ma20=110.0,
            price_vs_ma50=105.0,
            fear_greed_index=None
        )
        
        assert isinstance(report, RiskReport)
        assert report.fear_greed_index is None
        assert report.sentiment_score == 50.0
    
    def test_risk_score_validation(self):
        """Test that RiskReport validates score ranges."""
        # Valid report
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=3.0,
            volume_ratio=1.0,
            price_vs_ma20=100.0,
            price_vs_ma50=100.0,
            fear_greed_index=50
        )
        
        assert 0 <= report.risk_score <= 100
        assert 0 <= report.volatility_score <= 100
        assert 0 <= report.volume_anomaly_score <= 100
        assert 0 <= report.trend_score <= 100
        assert 0 <= report.sentiment_score <= 100
    
    def test_risk_score_timestamp(self):
        """Test that timestamp is set correctly."""
        import time
        expected_timestamp = int(time.time())
        
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=3.0,
            volume_ratio=1.0,
            price_vs_ma20=100.0,
            price_vs_ma50=100.0,
            fear_greed_index=50
        )
        
        assert report.timestamp >= expected_timestamp - 1
        assert report.timestamp <= expected_timestamp + 1
    
    def test_risk_score_custom_timestamp(self):
        """Test risk score with custom timestamp."""
        custom_timestamp = 1234567890
        
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=3.0,
            volume_ratio=1.0,
            price_vs_ma20=100.0,
            price_vs_ma50=100.0,
            fear_greed_index=50,
            timestamp=custom_timestamp
        )
        
        assert report.timestamp == custom_timestamp
    
    def test_risk_score_weighted_components(self):
        """Test that risk score uses correct weights."""
        # Create scenario where all components are at 100
        report = RiskEngine.calculate_risk_score(
            symbol="BTCUSDT",
            current_price=50000.0,
            atr_percent=6.0,  # 100
            volume_ratio=4.0,  # 100
            price_vs_ma20=130.0,  # 100
            price_vs_ma50=125.0,
            fear_greed_index=10  # ~100
        )
        
        # Expected: weighted sum
        expected = (
            100.0 * RiskEngine.VOLATILITY_WEIGHT +
            100.0 * RiskEngine.VOLUME_WEIGHT +
            100.0 * RiskEngine.TREND_WEIGHT +
            report.sentiment_score * RiskEngine.SENTIMENT_WEIGHT
        )
        
        assert report.risk_score == pytest.approx(expected, abs=0.1)

