import numpy as np


def calculate_performance_metrics(trades, equity_curve, initial_capital=5000):

    total_trades = len(trades)

    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]

    win_rate = len(wins) / total_trades if total_trades > 0 else 0

    total_profit = sum(wins)
    total_loss = abs(sum(losses))

    profit_factor = total_profit / total_loss if total_loss != 0 else 0

    # Returns
    returns = np.diff(equity_curve)

    avg_return = np.mean(returns) if len(returns) > 0 else 0
    std_return = np.std(returns) if len(returns) > 0 else 1

    sharpe_ratio = avg_return / std_return if std_return != 0 else 0

    # Max drawdown
    peak = equity_curve[0]
    max_drawdown = 0

    for equity in equity_curve:

        if equity > peak:
            peak = equity

        drawdown = (peak - equity) / peak

        if drawdown > max_drawdown:
            max_drawdown = drawdown

    return {
        "total_trades": total_trades,
        "win_rate": win_rate,
        "profit_factor": profit_factor,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown
    }