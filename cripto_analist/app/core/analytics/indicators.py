"""Technical indicators for risk analysis."""

from typing import List
import numpy as np


def calculate_atr(
    high_prices: List[float],
    low_prices: List[float],
    close_prices: List[float],
    period: int = 14
) -> float:
    """
    Calculate Average True Range (ATR).
    
    Args:
        high_prices: List of high prices
        low_prices: List of low prices
        close_prices: List of close prices
        period: Period for ATR calculation (default: 14)
    
    Returns:
        ATR value
    """
    if len(high_prices) < period + 1 or len(low_prices) < period + 1 or len(close_prices) < period + 1:
        raise ValueError(f"Not enough data points. Need at least {period + 1} candles.")
    
    true_ranges = []
    for i in range(1, len(close_prices)):
        tr1 = high_prices[i] - low_prices[i]
        tr2 = abs(high_prices[i] - close_prices[i - 1])
        tr3 = abs(low_prices[i] - close_prices[i - 1])
        true_ranges.append(max(tr1, tr2, tr3))
    
    # Calculate ATR as simple moving average of true ranges
    atr = np.mean(true_ranges[-period:])
    return float(atr)


def calculate_ma(prices: List[float], period: int) -> float:
    """
    Calculate Simple Moving Average.
    
    Args:
        prices: List of prices
        period: Period for MA calculation
    
    Returns:
        MA value
    """
    if len(prices) < period:
        raise ValueError(f"Not enough data points. Need at least {period} prices.")
    
    return float(np.mean(prices[-period:]))


def calculate_volume_anomaly(
    current_volume: float,
    volume_history: List[float],
    lookback_period: int = 24
) -> float:
    """
    Calculate volume anomaly as ratio of current volume to average volume.
    
    Args:
        current_volume: Current volume
        volume_history: Historical volume data
        lookback_period: Number of periods to look back (default: 24 for 24h)
    
    Returns:
        Volume anomaly ratio (e.g., 2.0 means current volume is 2x average)
    """
    if len(volume_history) < lookback_period:
        # Use available data if less than lookback_period
        avg_volume = np.mean(volume_history) if volume_history else current_volume
    else:
        avg_volume = np.mean(volume_history[-lookback_period:])
    
    if avg_volume == 0:
        return 1.0  # No anomaly if no historical data
    
    return float(current_volume / avg_volume)


def calculate_momentum_spike(
    close_prices: List[float],
    period: int = 10
) -> float:
    """
    Calculate momentum spike (acceleration of price movement).
    
    Args:
        close_prices: List of close prices
        period: Period for momentum calculation
    
    Returns:
        Momentum spike value (positive = upward acceleration, negative = downward)
    """
    if len(close_prices) < period * 2:
        return 0.0
    
    # Calculate rate of change
    recent_roc = (close_prices[-1] - close_prices[-period]) / close_prices[-period] * 100
    previous_roc = (close_prices[-period] - close_prices[-period * 2]) / close_prices[-period * 2] * 100
    
    # Momentum spike = acceleration (change in rate of change)
    momentum = recent_roc - previous_roc
    
    return float(momentum)


def calculate_tf_conflict(
    short_tf_prices: List[float],
    long_tf_prices: List[float],
    short_ma_period: int = 20,
    long_ma_period: int = 50
) -> float:
    """
    Calculate timeframe conflict (trend disagreement between timeframes).
    
    Args:
        short_tf_prices: Prices from shorter timeframe
        long_tf_prices: Prices from longer timeframe
        short_ma_period: MA period for short TF
        long_ma_period: MA period for long TF
    
    Returns:
        Conflict score (0-100, higher = more conflict)
    """
    if len(short_tf_prices) < short_ma_period or len(long_tf_prices) < long_ma_period:
        return 0.0
    
    # Calculate MA trends
    short_ma = calculate_ma(short_tf_prices, short_ma_period)
    long_ma = calculate_ma(long_tf_prices, long_ma_period)
    
    short_trend = (short_tf_prices[-1] - short_ma) / short_ma * 100
    long_trend = (long_tf_prices[-1] - long_ma) / long_ma * 100
    
    # Conflict = opposite signs or large divergence
    if (short_trend > 0 and long_trend < 0) or (short_trend < 0 and long_trend > 0):
        conflict = min(100.0, abs(short_trend) + abs(long_trend))
    else:
        # Divergence even if same direction
        conflict = abs(short_trend - long_trend) / 2.0
    
    return float(min(100.0, conflict))


def calculate_trend_instability(
    close_prices: List[float],
    ma20: float,
    ma50: float
) -> float:
    """
    Calculate trend instability (choppy/erratic trend).
    
    Args:
        close_prices: List of close prices
        ma20: MA20 value
        ma50: MA50 value
    
    Returns:
        Instability score (0-100, higher = more unstable)
    """
    if len(close_prices) < 20:
        return 0.0
    
    # Count MA crossings in recent period
    crossings = 0
    for i in range(max(0, len(close_prices) - 20), len(close_prices) - 1):
        ma20_local = calculate_ma(close_prices[:i+1], min(20, i+1))
        ma50_local = calculate_ma(close_prices[:i+1], min(50, i+1))
        
        # Check if price crossed MA
        if i > 0:
            prev_above_ma20 = close_prices[i-1] > ma20_local
            curr_above_ma20 = close_prices[i] > ma20_local
            if prev_above_ma20 != curr_above_ma20:
                crossings += 1
    
    # Instability based on crossings and MA divergence
    ma_divergence = abs(ma20 - ma50) / ma50 * 100
    instability = min(100.0, crossings * 10 + ma_divergence)
    
    return float(instability)

