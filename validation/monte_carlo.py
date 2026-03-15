import random
import numpy as np


def monte_carlo_simulation(trades, simulations=1000, initial_capital=5000):

    if not trades:
        return {
            "min_equity": initial_capital,
            "max_equity": initial_capital,
            "avg_equity": initial_capital,
            "worst_drawdown": 0,
            "avg_drawdown": 0
        }

    trades = [float(t) for t in trades]

    max_drawdowns = []
    final_equities = []

    for _ in range(simulations):

        shuffled = trades.copy()
        random.shuffle(shuffled)

        equity = initial_capital
        peak = equity
        max_dd = 0

        for t in shuffled:

            equity += t

            if equity > peak:
                peak = equity

            drawdown = peak - equity

            if drawdown > max_dd:
                max_dd = drawdown

        max_drawdowns.append(max_dd)
        final_equities.append(equity)

    return {
        "min_equity": float(min(final_equities)),
        "max_equity": float(max(final_equities)),
        "avg_equity": float(np.mean(final_equities)),
        "worst_drawdown": float(max(max_drawdowns)),
        "avg_drawdown": float(np.mean(max_drawdowns))
    }