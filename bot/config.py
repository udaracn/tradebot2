import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    API_KEY = os.getenv('BINANCE_API_KEY', '')
    API_SECRET = os.getenv('BINANCE_API_SECRET', '')

    # Trading Settings
    SYMBOL = os.getenv('TRADING_SYMBOL', 'BTCUSDT')
    TIMEFRAME = os.getenv('TRADING_TIMEFRAME', '1h')

    # Risk Management
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', '0.01'))  # 1% of balance
    MAX_DRAWDOWN = float(os.getenv('MAX_DRAWDOWN', '0.10'))  # 10% max drawdown
    MAX_CONCURRENT_POSITIONS = int(os.getenv('MAX_CONCURRENT_POSITIONS', '1'))

    # Paper Trading
    PAPER_TRADING = os.getenv('PAPER_TRADING', 'True').lower() == 'true'
    INITIAL_PAPER_BALANCE = float(os.getenv('INITIAL_PAPER_BALANCE', '10000'))

    # Logging
    LOG_FILE = 'bot.log'

    @classmethod
    def validate(cls):
        if not cls.PAPER_TRADING and (not cls.API_KEY or not cls.API_SECRET):
            print("WARNING: Live trading enabled but API keys are missing!")
            return False
        return True
