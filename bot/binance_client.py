from binance.client import Client
from bot.config import Config

class BinanceClient:
    def __init__(self):
        try:
            if Config.PAPER_TRADING:
                # For paper trading, we might not even need real keys if we simulate everything,
                # but usually we use a testnet or just dummy keys for the client object.
                self.client = Client(Config.API_KEY, Config.API_SECRET, testnet=True)
            else:
                self.client = Client(Config.API_KEY, Config.API_SECRET)
        except Exception as e:
            print(f"Warning: Could not initialize Binance Client: {e}")
            self.client = None

    def get_account_balance(self, asset='USDT'):
        try:
            balance = self.client.get_asset_balance(asset=asset)
            return float(balance['free']) if balance else 0.0
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return 0.0

    def get_symbol_price(self, symbol=Config.SYMBOL):
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"Error fetching price: {e}")
            return None

    def get_historical_klines(self, symbol, interval, start_str):
        try:
            return self.client.get_historical_klines(symbol, interval, start_str)
        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return None

    def create_market_order(self, symbol, side, quantity):
        try:
            return self.client.create_order(
                symbol=symbol,
                side=side,
                type=Client.ORDER_TYPE_MARKET,
                quantity=quantity
            )
        except Exception as e:
            print(f"Error creating market order: {e}")
            return None
