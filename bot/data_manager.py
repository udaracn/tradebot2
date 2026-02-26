import pandas as pd
from bot.binance_client import BinanceClient
from bot.config import Config
import threading
from binance import ThreadedWebsocketManager

class DataManager:
    def __init__(self, binance_client: BinanceClient):
        self.binance_client = binance_client
        self.data = pd.DataFrame()
        self.twm = ThreadedWebsocketManager(api_key=Config.API_KEY, api_secret=Config.API_SECRET)
        self.real_time_price = None

    def fetch_historical_data(self, symbol=Config.SYMBOL, interval=Config.TIMEFRAME, lookback='100 hours ago UTC'):
        klines = self.binance_client.get_historical_klines(symbol, interval, lookback)
        if not klines:
            return None

        df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'quote_asset_volume', 'number_of_trades', 'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'])

        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)

        cols_to_fix = ['open', 'high', 'low', 'close', 'volume']
        df[cols_to_fix] = df[cols_to_fix].apply(pd.to_numeric)

        self.data = df
        return df

    def handle_socket_message(self, msg):
        if msg['e'] == '24hrTicker':
            self.real_time_price = float(msg['c'])
        elif msg['e'] == 'kline':
            # Handle kline updates if needed
            pass

    def start_websocket(self):
        try:
            self.twm.start()
            self.twm.start_symbol_ticker_socket(callback=self.handle_socket_message, symbol=Config.SYMBOL)
        except Exception as e:
            print(f"Warning: Could not start websocket: {e}")

    def stop_websocket(self):
        self.twm.stop()
