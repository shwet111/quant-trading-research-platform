def calculate_factor_score(df):

    latest = df.iloc[-1]

    score = 0

    # Trend direction
    if latest["trend_direction"]:
        score += 25

    # Momentum
    if latest["momentum"] > 0:
        score += 15

    # Volume spike
    if latest["volume_ratio"] > 1.5:
        score += 15

    # Volatility expansion
    atr_mean = df["atr"].rolling(20).mean().iloc[-1]
    if latest["atr"] > atr_mean:
        score += 10

    # Breakout
    if latest["breakout"]:
        score += 15

    # ADX trend strength
    if latest["trend_strength"] > 25:
        score += 20

    return score