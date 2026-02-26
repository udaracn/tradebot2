import pytest
from bot.risk_manager import RiskManager

def test_calculate_position_size():
    rm = RiskManager()
    rm.risk_per_trade = 0.01 # 1%
    balance = 10000
    price = 50000

    # 1% of 10000 is 100. 100 / 50000 = 0.002
    size = rm.calculate_position_size(balance, price)
    assert size == 0.002

def test_can_open_position():
    rm = RiskManager()
    rm.max_positions = 2

    assert rm.can_open_position(0) == True
    assert rm.can_open_position(1) == True
    assert rm.can_open_position(2) == False

def test_stop_loss_take_profit():
    rm = RiskManager()
    entry = 100

    assert rm.get_stop_loss_price(entry, 'BUY', 0.05) == pytest.approx(95)
    assert rm.get_take_profit_price(entry, 'BUY', 0.10) == pytest.approx(110)
