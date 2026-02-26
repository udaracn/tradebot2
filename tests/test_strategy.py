import pandas as pd
import pytest
from bot.strategy import Strategy

def test_calculate_indicators():
    strat = Strategy(short_window=5, long_window=10, rsi_period=5)
    data = {
        'close': [100, 102, 101, 105, 107, 108, 110, 109, 111, 115, 120]
    }
    df = pd.DataFrame(data)
    df_calc = strat.calculate_indicators(df)

    assert 'ema_short' in df_calc.columns
    assert 'ema_long' in df_calc.columns
    assert 'rsi' in df_calc.columns
    assert len(df_calc) == len(df)

def test_generate_signals():
    strat = Strategy(short_window=2, long_window=5, rsi_period=2)
    data = {
        'close': [100, 101, 105, 102, 98, 95, 90, 92, 95, 100, 105]
    }
    df = pd.DataFrame(data)
    df_signals = strat.generate_signals(df)

    assert 'signal' in df_signals.columns
    # Check if there are any signals generated
    assert (df_signals['signal'] != 0).any()
