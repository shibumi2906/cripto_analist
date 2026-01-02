"""Unit tests for technical indicators."""

import pytest
from app.core.analytics.indicators import calculate_atr, calculate_ma, calculate_volume_anomaly


class TestCalculateATR:
    """Tests for ATR calculation."""
    
    def test_atr_basic_calculation(self):
        """Test basic ATR calculation."""
        high = [100, 102, 105, 103, 107]
        low = [98, 100, 103, 101, 105]
        close = [99, 101, 104, 102, 106]
        
        atr = calculate_atr(high, low, close, period=3)
        assert isinstance(atr, float)
        assert atr > 0
    
    def test_atr_insufficient_data(self):
        """Test ATR with insufficient data."""
        high = [100, 102]
        low = [98, 100]
        close = [99, 101]
        
        with pytest.raises(ValueError, match="Not enough data points"):
            calculate_atr(high, low, close, period=14)
    
    def test_atr_single_candle(self):
        """Test ATR with single candle (should fail)."""
        high = [100]
        low = [98]
        close = [99]
        
        with pytest.raises(ValueError):
            calculate_atr(high, low, close, period=1)
    
    def test_atr_volatile_market(self):
        """Test ATR with high volatility."""
        high = [100, 110, 120, 115, 125]
        low = [95, 105, 115, 110, 120]
        close = [98, 108, 118, 113, 123]
        
        atr = calculate_atr(high, low, close, period=3)
        assert atr > 5  # Should be high for volatile market


class TestCalculateMA:
    """Tests for Moving Average calculation."""
    
    def test_ma_basic_calculation(self):
        """Test basic MA calculation."""
        prices = [100, 102, 104, 106, 108]
        ma = calculate_ma(prices, period=3)
        assert ma == pytest.approx(106.0, abs=0.01)
    
    def test_ma_insufficient_data(self):
        """Test MA with insufficient data."""
        prices = [100, 102]
        
        with pytest.raises(ValueError, match="Not enough data points"):
            calculate_ma(prices, period=5)
    
    def test_ma_single_period(self):
        """Test MA with period=1."""
        prices = [100, 102, 104]
        ma = calculate_ma(prices, period=1)
        assert ma == pytest.approx(104.0, abs=0.01)
    
    def test_ma_all_periods(self):
        """Test MA using all available data."""
        prices = [100, 102, 104, 106, 108]
        ma = calculate_ma(prices, period=5)
        assert ma == pytest.approx(104.0, abs=0.01)


class TestCalculateVolumeAnomaly:
    """Tests for volume anomaly calculation."""
    
    def test_volume_anomaly_normal(self):
        """Test volume anomaly with normal volume."""
        current_volume = 1000.0
        volume_history = [950, 1000, 1050, 980, 1020] * 5
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        assert ratio == pytest.approx(1.0, abs=0.1)
    
    def test_volume_anomaly_high(self):
        """Test volume anomaly with high volume."""
        current_volume = 5000.0
        volume_history = [1000] * 24
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        assert ratio == pytest.approx(5.0, abs=0.1)
    
    def test_volume_anomaly_low(self):
        """Test volume anomaly with low volume."""
        current_volume = 200.0
        volume_history = [1000] * 24
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        assert ratio == pytest.approx(0.2, abs=0.1)
    
    def test_volume_anomaly_insufficient_history(self):
        """Test volume anomaly with insufficient history."""
        current_volume = 1000.0
        volume_history = [950, 1000, 1050]
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        # Should use available data
        assert ratio > 0
    
    def test_volume_anomaly_empty_history(self):
        """Test volume anomaly with empty history."""
        current_volume = 1000.0
        volume_history = []
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        assert ratio == 1.0  # No anomaly if no historical data
    
    def test_volume_anomaly_zero_average(self):
        """Test volume anomaly with zero average volume."""
        current_volume = 1000.0
        volume_history = [0] * 24
        
        ratio = calculate_volume_anomaly(current_volume, volume_history, lookback_period=24)
        assert ratio == 1.0  # Should return 1.0 if average is zero

