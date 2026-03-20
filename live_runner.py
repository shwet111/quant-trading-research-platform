import json
import os
from data.data_fetcher import fetch_data
from features.indicators import add_indicators
from features.feature_engineering import generate_features
from factors.factor_scoring import calculate_factor_score
from strategy.signal_engine import generate_signal
from execution.portfolio import Portfolio
from risk.risk_engine import RiskEngine
from execution.paper_executor import PaperExecutor

def run_live_execution():
    config_path = "configs/indian_equity_config.json"
    
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    symbol = config['symbol']
    exchange = config['exchange']
    tf = config['entry_timeframe']
    bars = config['data_bars']
    init_cap = config['capital_settings']['initial_capital']
    
    # Initialize Managers
    portfolio = Portfolio(initial_capital=init_cap, state_file=f"portfolio_{symbol}.json")
    risk_engine = RiskEngine(portfolio, config)
    executor = PaperExecutor(portfolio, config)
    
    print(f"--- LIVE EXECUTION SCAN: {symbol} ---")
    print(f"Current Portfolio Cash: INR {portfolio.current_cash:.2f}")
    
    # 1. Fetch Latest Data
    try:
        df = fetch_data(symbol, exchange, tf, bars)
        if df is None or df.empty:
            print("[ERROR] Data fetch returned empty result. Check connection or symbol.")
            return
            
        df = add_indicators(df)
        df = generate_features(df)
        
        # Ensure we have enough bars for indicators and features
        if len(df) < 50:
            print("[WARNING] Insufficient data bars for reliable signals. Waiting for more data...")
            return
            
        df["trend_direction"] = df["close"] > df["ema50"]
    except Exception as e:
        print(f"[CRITICAL ERROR] Pipeline failure: {e}")
        return

    
    latest = df.iloc[-1]
    current_price = latest['close']
    atr = latest.get('atr', 0.0)
    
    # 2. Check Signals
    score = calculate_factor_score(df)
    trend = latest["trend_direction"]
    signal = generate_signal(score, df, trend)
    
    print(f"Factor Score: {score} | Signal: {signal}")
    
    # 3. Execute Trade if necessary
    if signal != "NO_TRADE":
        # Check if we already have this position to avoid double entry
        # Note: PaperExecutor handles flipping, but we check if signal matches current side
        has_pos = symbol in portfolio.open_positions
        current_side = portfolio.open_positions[symbol]['side'] if has_pos else "FLAT"
        
        if signal == current_side:
            print(f"Skipping: Already in {signal} position.")
        else:
            print(f"Executing {signal} at {current_price}...")
            approved, size, sl, tp, msg = risk_engine.evaluate_trade(
                symbol, signal, current_price, atr
            )
            
            if approved:
                executor.execute_signal(symbol, signal, size, current_price)
                print(f"TRADE PLACED: {size} units. SL: {sl:.2f}, TP: {tp:.2f}")
                portfolio.save_state()
            else:
                print(f"TRADE REJECTED: {msg}")
    else:
        print("No actionable signal found right now.")
        
    # Mark to market
    portfolio.update_mark_price(symbol, current_price, config['market_mechanics'].get('lot_size', 1))
    print(f"Final Equity: INR {portfolio.equity:.2f}")

if __name__ == "__main__":
    run_live_execution()
