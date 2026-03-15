from config import SYMBOL, EXCHANGE, DATA_BARS
from config import ENTRY_TIMEFRAME, TREND_TIMEFRAME

from data.data_fetcher import fetch_data
from features.indicators import add_indicators
from features.feature_engineering import generate_features

from factors.factor_scoring import calculate_factor_score
from strategy.signal_engine import generate_signal

from backtest.backtest_engine import run_backtest
from optimization.parameter_optimizer import optimize_parameters
from validation.walk_forward import walk_forward_test
from validation.monte_carlo import monte_carlo_simulation
from backtest.strategy_diagnostics import generate_diagnostics

from backtest.visualization import plot_equity_curve, plot_drawdown


# -----------------------------
# Step 1: Fetch Market Data
# -----------------------------

print("Fetching entry timeframe data...")

entry_df = fetch_data(SYMBOL, EXCHANGE, ENTRY_TIMEFRAME, DATA_BARS)

print("Fetching trend timeframe data...")

trend_df = fetch_data(SYMBOL, EXCHANGE, TREND_TIMEFRAME, DATA_BARS)


# Data Validation
if entry_df is None or entry_df.empty:
    raise ValueError("Entry timeframe data fetch failed")

if trend_df is None or trend_df.empty:
    raise ValueError("Trend timeframe data fetch failed")


# -----------------------------
# Step 2: Indicators
# -----------------------------

entry_df = add_indicators(entry_df)
trend_df = add_indicators(trend_df)


# -----------------------------
# Step 3: Feature Engineering
# -----------------------------

entry_df = generate_features(entry_df)


# -----------------------------
# Step 4: Trend Direction
# -----------------------------

entry_df["trend_direction"] = entry_df["close"] > entry_df["ema50"]

trend_direction = entry_df.iloc[-1]["trend_direction"]

print("Trend Direction:", trend_direction)


# -----------------------------
# Step 5: Generate Signal
# -----------------------------

score = calculate_factor_score(entry_df)

signal = generate_signal(score, entry_df, trend_direction)

print("Factor Score:", score)
print("Signal:", signal)


# -----------------------------
# Step 6: Backtest Signal Function
# -----------------------------

def signal_function(df):

    if len(df) < 50:
        return "NO_TRADE"

    score = calculate_factor_score(df)

    trend_direction = df.iloc[-1]["trend_direction"]

    return generate_signal(score, df, trend_direction)


# -----------------------------
# Step 7: Run Backtest
# -----------------------------

print("\nRunning Backtest...")

results = run_backtest(entry_df, signal_function)

print("\nBacktest Results")
print("-----------------------")

print("Total Trades:", results["total_trades"])
print("Win Rate:", round(results["win_rate"] * 100, 2), "%")
print("Profit Factor:", round(results["profit_factor"], 2))
print("Sharpe Ratio:", round(results["sharpe_ratio"], 2))
print("Max Drawdown:", round(results["max_drawdown"] * 100, 2), "%")
print("Final Capital:", round(results["final_capital"], 2))


# -----------------------------
# Optimization
# -----------------------------

print("\nRunning Parameter Optimization...")

best = optimize_parameters(entry_df)

print("\nBest Strategy Parameters")
print(best)


# -----------------------------
# Walk Forward
# -----------------------------

print("\nRunning Walk Forward Test...")

wf_results = walk_forward_test(entry_df)

print("\nWalk Forward Results")

for r in wf_results:
    print(r)


# -----------------------------
# Monte Carlo
# -----------------------------

print("\nRunning Monte Carlo Simulation...")

mc_results = monte_carlo_simulation(results["trades"])

print("\nMonte Carlo Results")

print("Min Equity:", mc_results["min_equity"])
print("Max Equity:", mc_results["max_equity"])
print("Avg Equity:", mc_results["avg_equity"])
print("Worst Drawdown:", mc_results["worst_drawdown"])
print("Avg Drawdown:", mc_results["avg_drawdown"])


# -----------------------------
# Diagnostics
# -----------------------------

diagnostics = generate_diagnostics(results["trades"])

print("\nStrategy Diagnostics")
print("-----------------------")

print("Average Win:", round(diagnostics["avg_win"], 2))
print("Average Loss:", round(diagnostics["avg_loss"], 2))
print("Largest Win:", round(diagnostics["largest_win"], 2))
print("Largest Loss:", round(diagnostics["largest_loss"], 2))
print("Expectancy per Trade:", round(diagnostics["expectancy"], 2))

print("Strategy Type:", diagnostics["strategy_type"])
print("Risk Level:", diagnostics["risk_level"])
print("Edge Quality:", diagnostics["edge_quality"])