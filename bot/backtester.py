import pandas as pd
import numpy as np
from bot.strategy import Strategy
from bot.config import Config
from tqdm import tqdm

class Backtester:
    def __init__(self, df, strategy: Strategy, initial_balance=10000, progress_callback=None):
        self.df = df
        self.strategy = strategy
        self.initial_balance = initial_balance
        self.progress_callback = progress_callback
        self.balance = initial_balance
        self.positions = []
        self.trades = []

    def run(self):
        df_signals = self.strategy.generate_signals(self.df)

        total_steps = len(df_signals)
        for i, (timestamp, row) in enumerate(tqdm(df_signals.iterrows(), total=total_steps, desc="Running Backtest")):
            if self.progress_callback:
                self.progress_callback(int((i + 1) / total_steps * 100))

            signal = row['signal']
            price = row['close']

            if signal == 1 and not self.positions:
                # Buy
                quantity = self.balance / price
                self.balance = 0
                self.positions.append({'price': price, 'quantity': quantity, 'time': timestamp})
                self.trades.append({'time': timestamp, 'side': 'BUY', 'price': price, 'quantity': quantity})

            elif signal == -1 and self.positions:
                # Sell
                pos = self.positions.pop()
                self.balance = pos['quantity'] * price
                self.trades.append({'time': timestamp, 'side': 'SELL', 'price': price, 'quantity': pos['quantity']})

        final_value = self.balance
        if self.positions:
            final_value += self.positions[0]['quantity'] * df_signals.iloc[-1]['close']

        return self.calculate_metrics(final_value)

    def calculate_metrics(self, final_value):
        total_return = (final_value - self.initial_balance) / self.initial_balance

        # Calculate daily returns for Sharpe ratio
        # (This is simplified as we might have different timeframes)
        returns = []
        if len(self.trades) >= 2:
            balance_curve = [self.initial_balance]
            curr_bal = self.initial_balance
            for i in range(0, len(self.trades), 2):
                if i+1 < len(self.trades):
                    buy = self.trades[i]
                    sell = self.trades[i+1]
                    profit = (sell['price'] - buy['price']) * buy['quantity']
                    curr_bal += profit
                    balance_curve.append(curr_bal)

            df_returns = pd.Series(balance_curve).pct_change().dropna()
            sharpe = (df_returns.mean() / df_returns.std() * np.sqrt(252)) if not df_returns.empty and df_returns.std() != 0 else 0

            # Max Drawdown
            cum_rets = pd.Series(balance_curve)
            running_max = cum_rets.cummax()
            drawdown = (cum_rets - running_max) / running_max
            max_drawdown = drawdown.min()
        else:
            sharpe = 0
            max_drawdown = 0

        metrics = {
            'initial_balance': self.initial_balance,
            'final_value': final_value,
            'total_return_pct': float(total_return * 100),
            'number_of_trades': len(self.trades),
            'sharpe_ratio': float(sharpe),
            'max_drawdown': float(max_drawdown * 100)
        }
        return metrics

if __name__ == "__main__":
    # Mock data for verification
    print("Generating mock data for backtest...")
    dates = pd.date_range(start='2023-01-01', periods=100, freq='h')
    data = {
        'open': np.linspace(20000, 25000, 100) + np.random.normal(0, 100, 100),
        'high': np.linspace(20100, 25100, 100) + np.random.normal(0, 100, 100),
        'low': np.linspace(19900, 24900, 100) + np.random.normal(0, 100, 100),
        'close': np.linspace(20000, 25000, 100) + np.random.normal(0, 100, 100),
        'volume': np.random.uniform(1, 10, 100)
    }
    df = pd.DataFrame(data, index=dates)

    strat = Strategy(short_window=2, long_window=5, rsi_period=5)
    bt = Backtester(df, strat)
    results = bt.run()
    print("Backtest Results:", results)
