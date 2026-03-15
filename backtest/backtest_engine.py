from backtest.trade_simulator import simulate_trades
from backtest.performance_metrics import calculate_performance_metrics


def run_backtest(df, signal_function):

    trades, final_capital, equity_curve, trade_log  = simulate_trades(df, signal_function)

    metrics = calculate_performance_metrics(trades, equity_curve)

    return {
        "total_trades": metrics["total_trades"],
        "win_rate": metrics["win_rate"],
        "profit_factor": metrics["profit_factor"],
        "sharpe_ratio": metrics["sharpe_ratio"],
        "max_drawdown": metrics["max_drawdown"],
        "final_capital": final_capital,
        "trades": trades,
        "equity_curve": equity_curve,
        "trade_log": trade_log
    
    }