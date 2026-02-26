from bot.config import Config
from bot.binance_client import BinanceClient
import time

class ExecutionEngine:
    def __init__(self, binance_client: BinanceClient):
        self.binance_client = binance_client
        self.positions = []
        self.trade_history = []
        self.paper_balance = Config.INITIAL_PAPER_BALANCE
        self.cumulative_pnl_pct = 0.0

    def execute_order(self, symbol, side, quantity, price=None):
        if Config.PAPER_TRADING:
            return self._execute_paper_order(symbol, side, quantity, price)
        else:
            return self._execute_live_order(symbol, side, quantity)

    def _execute_paper_order(self, symbol, side, quantity, price):
        if not price:
            price = self.binance_client.get_symbol_price(symbol)

        cost = quantity * price
        if side == 'BUY':
            if cost > self.paper_balance:
                print("Insufficient paper balance")
                return None
            self.paper_balance -= cost
        else:
            # Calculate P&L for closed position
            if self.positions:
                entry_price = self.positions[0]['price']
                trade_pnl_pct = (price - entry_price) / entry_price
                self.cumulative_pnl_pct += trade_pnl_pct
            self.paper_balance += cost

        order = {
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'status': 'FILLED',
            'time': time.time(),
            'stop_loss': price * 0.98 if side == 'BUY' else price * 1.02,
            'take_profit': price * 1.04 if side == 'BUY' else price * 0.96
        }
        self.trade_history.append(order)

        if side == 'BUY':
            self.positions.append(order)
        else:
            # Simple exit logic: remove first position (FIFO)
            if self.positions:
                self.positions.pop(0)

        return order

    def _execute_live_order(self, symbol, side, quantity):
        order = self.binance_client.create_market_order(symbol, side, quantity)
        if order:
            self.trade_history.append(order)
            if side == 'BUY':
                self.positions.append(order)
            else:
                if self.positions:
                    self.positions.pop(0)
        return order

    def create_limit_order(self, symbol, side, quantity, price):
        if Config.PAPER_TRADING:
            # Paper trading limit order (simplified as immediate fill if price matches)
            return self._execute_paper_order(symbol, side, quantity, price)
        else:
            try:
                from binance.client import Client
                return self.binance_client.client.create_order(
                    symbol=symbol,
                    side=side,
                    type=Client.ORDER_TYPE_LIMIT,
                    timeInForce=Client.TIME_IN_FORCE_GTC,
                    quantity=quantity,
                    price=str(price)
                )
            except Exception as e:
                print(f"Error creating limit order: {e}")
                return None

    def get_open_positions(self):
        return self.positions

    def get_trade_history(self):
        return self.trade_history

    def get_balance(self):
        if Config.PAPER_TRADING:
            return self.paper_balance
        else:
            return self.binance_client.get_account_balance('USDT')
