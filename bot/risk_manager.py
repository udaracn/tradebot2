from bot.config import Config

class RiskManager:
    def __init__(self):
        self.max_positions = Config.MAX_CONCURRENT_POSITIONS
        self.risk_per_trade = Config.RISK_PER_TRADE
        self.current_drawdown = 0.0
        self.max_drawdown = Config.MAX_DRAWDOWN

    def calculate_position_size(self, balance, price):
        """Calculates quantity to buy based on risk per trade."""
        if price <= 0: return 0
        risk_amount = balance * self.risk_per_trade
        # Simplified: for market order, quantity = risk_amount / price
        # In a real scenario, you'd consider stop loss distance for sizing.
        quantity = risk_amount / price
        return round(quantity, 6)

    def check_circuit_breaker(self, total_pnl_pct):
        if total_pnl_pct <= -self.max_drawdown:
            return True  # Halt trading
        return False

    def can_open_position(self, current_positions_count):
        return current_positions_count < self.max_positions

    def get_stop_loss_price(self, entry_price, side, stop_pct=0.02):
        if side == 'BUY':
            return entry_price * (1 - stop_pct)
        else:
            return entry_price * (1 + stop_pct)

    def get_take_profit_price(self, entry_price, side, tp_pct=0.04):
        if side == 'BUY':
            return entry_price * (1 + tp_pct)
        else:
            return entry_price * (1 - tp_pct)
