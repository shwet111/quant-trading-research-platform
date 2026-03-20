import json
import time

from data.data_fetcher import fetch_data
from features.indicators import add_indicators
from features.feature_engineering import generate_features
from factors.factor_scoring import calculate_factor_score
from strategy.signal_engine import generate_signal

from execution.portfolio import Portfolio
from risk.risk_engine import RiskEngine
from execution.paper_executor import PaperExecutor

def run_training_simulation(config_path: str):
    print(f"--- INIT TRAINING LOOP: {config_path} ---")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    symbol = config['symbol']
    exchange = config['exchange']
    tf = config['entry_timeframe']
    bars = config['data_bars']
    init_cap = config['capital_settings']['initial_capital']
    
    # 1. Initialize State Managers
    portfolio = Portfolio(initial_capital=init_cap, state_file=f"portfolio_{symbol}.json")
    risk_engine = RiskEngine(portfolio, config)
    executor = PaperExecutor(portfolio, config)
    
    # 2. Fetch Data (simulating history block)
    print(f"Fetching {bars} bars of {symbol} ({exchange}) on {tf} timeframe...")
    df = fetch_data(symbol, exchange, tf, bars)
    if df is None or df.empty:
        print("Failed to fetch data.")
        return
        
    # Pre-calculate indicators on full set (for speed in training mode)
    # In live mode, this would apply to rolling window
    df = add_indicators(df)
    df = generate_features(df)
    
    # Needs trend timeframe simulated simply here based on daily EMA
    df["trend_direction"] = df["close"] > df["ema50"]
    
    # 3. Bar-by-bar Event Loop
    print("\n--- BEGIN SIMULATION LOOP ---")
    current_signal = "FLAT"
    trades_taken = 0
    
    # We start later to ensure indicators have warmed up (e.g. 50 bars)
    for i in range(50, len(df)):
        # To simulate realistic streaming, the "current" bar is what we just closed
        row = df.iloc[i]
        current_price = row['close']
        atr = row.get('atr', 0.0)
        
        # Calculate signal at this exact snapshot
        # Note: In real live trading, slice df.iloc[:i+1] and calculate last score
        window_df = df.iloc[:i+1].copy()
        
        score = calculate_factor_score(window_df)
        trend = row["trend_direction"]
        
        new_signal = generate_signal(score, window_df, trend)
        
        # Did signal change?
        if new_signal != current_signal and new_signal != "NO_TRADE":
            print(f"[{row['datetime']}] Signal Change: {current_signal} -> {new_signal} | Score: {score}")
            current_signal = new_signal
            
            # Request Risk Approval
            approved, size, sl, tp, msg = risk_engine.evaluate_trade(
                symbol, current_signal, current_price, atr
            )
            
            if approved:
                print(f"[{row['datetime']}] RISK APPROVED: Size: {size:.4f} | SL: {sl:.4f} | TP: {tp:.4f}")
                executor.execute_signal(symbol, current_signal, size, current_price)
                trades_taken += 1
            else:
                print(f"[{row['datetime']}] RISK REJECTED: {msg}")
                
        # Continously mark-to-market Open Positions
        portfolio.update_mark_price(symbol, current_price, config['market_mechanics'].get('lot_size', 1))

    # 4. Simulation Summary
    print("\n--- SIMULATION COMPLETE ---")
    print(f"Total Trades Taken: {trades_taken}")
    print(f"Starting Capital:   {portfolio.initial_capital:.2f}")
    if portfolio.open_positions:
        # Flatten at end of run to realize final metrics
        print("Flattening open positions to calculate final PnL...")
        executor.execute_signal(symbol, "FLAT", 0, df.iloc[-1]['close'])
        
    print(f"Final Realized PnL: {portfolio.realized_pnl:.2f}")
    print(f"Final Account Cash: {portfolio.current_cash:.2f}")
    
    pnl_pct = (portfolio.current_cash - portfolio.initial_capital) / portfolio.initial_capital * 100
    print(f"Simulation ROI:     {pnl_pct:.2f}%")

if __name__ == "__main__":
    # Example runner
    run_training_simulation("configs/indian_equity_config.json")
