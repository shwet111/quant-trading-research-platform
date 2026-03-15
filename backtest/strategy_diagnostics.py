import numpy as np


def generate_diagnostics(trades):

    if len(trades) == 0:
        return {"message": "No trades generated"}

    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]

    avg_win = np.mean(wins) if wins else 0
    avg_loss = np.mean(losses) if losses else 0

    largest_win = max(wins) if wins else 0
    largest_loss = min(losses) if losses else 0

    win_rate = len(wins) / len(trades)

    expectancy = (win_rate * avg_win) + ((1 - win_rate) * avg_loss)

    # Strategy classification
    if win_rate < 0.4 and avg_win > abs(avg_loss):
        strategy_type = "Trend Following"
    elif win_rate > 0.6:
        strategy_type = "Mean Reversion"
    else:
        strategy_type = "Mixed"

    # Risk classification
    if abs(largest_loss) > 100:
        risk_level = "High"
    elif abs(largest_loss) > 50:
        risk_level = "Moderate"
    else:
        risk_level = "Low"

    # Edge quality
    if expectancy > 20:
        edge_quality = "Strong"
    elif expectancy > 5:
        edge_quality = "Moderate"
    else:
        edge_quality = "Weak"

    return {
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "largest_win": largest_win,
        "largest_loss": largest_loss,
        "expectancy": expectancy,
        "strategy_type": strategy_type,
        "risk_level": risk_level,
        "edge_quality": edge_quality
    }