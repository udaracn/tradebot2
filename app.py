from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from bot.config import Config
from bot.binance_client import BinanceClient
from bot.data_manager import DataManager
from bot.strategy import Strategy
from bot.execution import ExecutionEngine
from bot.risk_manager import RiskManager
from bot.backtester import Backtester
import threading
import time

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize bot components
binance_client = BinanceClient()
data_manager = DataManager(binance_client)
strategy = Strategy()
execution_engine = ExecutionEngine(binance_client)
risk_manager = RiskManager()

bot_running = False

def bot_loop():
    global bot_running
    while bot_running:
        try:
            df = data_manager.fetch_historical_data()
            if df is not None:
                current_price = data_manager.real_time_price or df.iloc[-1]['close']
                balance = execution_engine.get_balance()

                # 1. Check Circuit Breaker (dummy P&L for now)
                # In real use, you'd track cumulative P&L
                if risk_manager.check_circuit_breaker(0.0): # placeholder 0.0
                    bot_running = False
                    socketio.emit('bot_update', {'message': 'Circuit breaker triggered! Stopping bot.'})
                    break

                # 2. Manage Open Positions (SL/TP)
                for pos in execution_engine.get_open_positions():
                    # Simplified SL/TP check
                    sl = risk_manager.get_stop_loss_price(pos['price'], 'BUY')
                    tp = risk_manager.get_take_profit_price(pos['price'], 'BUY')

                    if current_price <= sl:
                        execution_engine.execute_order(Config.SYMBOL, 'SELL', pos['quantity'], current_price)
                        socketio.emit('bot_update', {'message': f'Stop Loss triggered at {current_price}'})
                    elif current_price >= tp:
                        execution_engine.execute_order(Config.SYMBOL, 'SELL', pos['quantity'], current_price)
                        socketio.emit('bot_update', {'message': f'Take Profit triggered at {current_price}'})

                # 3. Strategy Signals
                signal = strategy.get_latest_signal(df)
                if signal == 1:
                    if risk_manager.can_open_position(len(execution_engine.get_open_positions())):
                        quantity = risk_manager.calculate_position_size(balance, current_price)
                        execution_engine.execute_order(Config.SYMBOL, 'BUY', quantity, current_price)
                        socketio.emit('bot_update', {'message': f'Buy order executed at {current_price}'})

                elif signal == -1:
                    if execution_engine.get_open_positions():
                        for pos in execution_engine.get_open_positions():
                             execution_engine.execute_order(Config.SYMBOL, 'SELL', pos['quantity'], current_price)
                        socketio.emit('bot_update', {'message': f'Sell order executed at {current_price}'})

                # Send status update to dashboard
                socketio.emit('status_update', {
                    'price': current_price,
                    'balance': execution_engine.get_balance(),
                    'positions': len(execution_engine.get_open_positions()),
                    'running': bot_running
                })
        except Exception as e:
            print(f"Error in bot loop: {e}")

        time.sleep(60) # Run every minute

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    return jsonify({
        'running': bot_running,
        'balance': execution_engine.get_balance(),
        'positions': execution_engine.get_open_positions(),
        'history': execution_engine.get_trade_history()
    })

@app.route('/api/start', methods=['POST'])
def start_bot():
    global bot_running
    if not bot_running:
        bot_running = True
        data_manager.start_websocket()
        threading.Thread(target=bot_loop, daemon=True).start()
    return jsonify({'status': 'started'})

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    global bot_running
    bot_running = False
    data_manager.stop_websocket()
    return jsonify({'status': 'stopped'})

@app.route('/api/manual_buy', methods=['POST'])
def manual_buy():
    price = data_manager.real_time_price or binance_client.get_symbol_price()
    balance = execution_engine.get_balance()
    quantity = risk_manager.calculate_position_size(balance, price)
    order = execution_engine.execute_order(Config.SYMBOL, 'BUY', quantity, price)
    if order:
        socketio.emit('bot_update', {'message': f'Manual Buy executed at {price}'})
        return jsonify({'status': 'success', 'order': order})
    return jsonify({'status': 'failed'}), 400

@app.route('/api/backtest', methods=['POST'])
def run_backtest():
    df = data_manager.fetch_historical_data()
    if df is not None:
        def progress(p):
            socketio.emit('progress_update', {'task': 'Backtesting', 'percentage': p})

        bt = Backtester(df, strategy, progress_callback=progress)
        results = bt.run()
        return jsonify(results)
    return jsonify({'status': 'failed'}), 400

@app.route('/api/manual_sell', methods=['POST'])
def manual_sell():
    price = data_manager.real_time_price or binance_client.get_symbol_price()
    if execution_engine.get_open_positions():
        pos = execution_engine.get_open_positions()[0]
        order = execution_engine.execute_order(Config.SYMBOL, 'SELL', pos['quantity'], price)
        if order:
            socketio.emit('bot_update', {'message': f'Manual Sell executed at {price}'})
            return jsonify({'status': 'success', 'order': order})
    return jsonify({'status': 'failed'}), 400

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
