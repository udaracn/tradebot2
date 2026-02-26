import pandas as pd
import numpy as np

class Strategy:
    def __init__(self, short_window=20, long_window=50, rsi_period=14):
        self.short_window = short_window
        self.long_window = long_window
        self.rsi_period = rsi_period

    def calculate_indicators(self, df):
        df = df.copy()
        df['ema_short'] = df['close'].ewm(span=self.short_window, adjust=False).mean()
        df['ema_long'] = df['close'].ewm(span=self.long_window, adjust=False).mean()

        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        return df

    def generate_signals(self, df):
        df = self.calculate_indicators(df)
        df['signal'] = 0

        # Buy signal: Short EMA crosses above Long EMA and RSI < 70
        df.loc[(df['ema_short'] > df['ema_long']) & (df['ema_short'].shift(1) <= df['ema_long'].shift(1)) & (df['rsi'] < 70), 'signal'] = 1

        # Sell signal: Short EMA crosses below Long EMA or RSI > 70
        df.loc[(df['ema_short'] < df['ema_long']) & (df['ema_short'].shift(1) >= df['ema_long'].shift(1)), 'signal'] = -1

        return df

    def get_latest_signal(self, df):
        df_signals = self.generate_signals(df)
        if len(df_signals) < 2:
            return 0
        return df_signals.iloc[-1]['signal']
