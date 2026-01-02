"""Unit tests for new indicators (momentum, TF conflict, etc.)."""

import pytest
from app.core.analytics.indicators import (
    calculate_momentum_spike,
    calculate_tf_conflict,
    calculate_trend_instability
)


class TestMomentumSpike:
    """Tests for momentum spike calculation."""
    
    def test_momentum_spike_positive(self):
        """Test positive momentum spike (acceleration)."""
        # First 10 periods: slow growth (100->110, +10%)
        # Last 10 periods: fast growth (110->130, +18.18%)
        # This creates positive acceleration
        prices = [100] * 10 + [110] * 10 + [130]
        momentum = calculate_momentum_spike(prices, period=10)
        assert momentum > 0
    
    def test_momentum_spike_negative(self):
        """Test negative momentum spike (acceleration of decline)."""
        # First 10 periods: slow decline (120->110, -8.33%)
        # Last 10 periods: fast decline (110->90, -18.18%)
        # This creates negative acceleration (acceleration of decline)
        prices = [120] * 10 + [110] * 10 + [90]
        momentum = calculate_momentum_spike(prices, period=10)
        assert momentum < 0
    
    def test_momentum_spike_insufficient_data(self):
        """Test momentum with insufficient data."""
        prices = [100, 101, 102]
        momentum = calculate_momentum_spike(prices, period=10)
        assert momentum == 0.0


class TestTFConflict:
    """Tests for timeframe conflict calculation."""
    
    def test_tf_conflict_opposite_trends(self):
        """Test conflict with opposite trends."""
        # Short TF: uptrend (100 -> 120)
        short_tf = [100 + i for i in range(60)]
        # Long TF: downtrend (120 -> 100)
        long_tf = [120 - i for i in range(60)]
        
        conflict = calculate_tf_conflict(short_tf, long_tf, 20, 50)
        assert conflict > 0
    
    def test_tf_conflict_same_trends(self):
        """Test conflict with same trends."""
        short_tf = [100, 102, 104, 106, 108, 110] * 10
        long_tf = [100, 102, 104, 106, 108, 110] * 10
        
        conflict = calculate_tf_conflict(short_tf, long_tf, 20, 50)
        assert conflict >= 0


class TestTrendInstability:
    """Tests for trend instability calculation."""
    
    def test_trend_instability_choppy(self):
        """Test instability with choppy trend."""
        prices = [100, 102, 98, 104, 96, 106, 94, 108, 92, 110] * 10
        ma20 = 100.0
        ma50 = 100.0
        
        instability = calculate_trend_instability(prices, ma20, ma50)
        assert instability > 0
    
    def test_trend_instability_stable(self):
        """Test instability with stable trend."""
        prices = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110] * 10
        ma20 = 105.0
        ma50 = 105.0
        
        instability = calculate_trend_instability(prices, ma20, ma50)
        assert instability >= 0

