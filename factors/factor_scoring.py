from regime.market_regime import detect_market_regime

def calculate_factor_score(df):
    latest = df.iloc[-1]
    score = 0
    regime = detect_market_regime(df)

    # Directional Factors
    if latest["trend_direction"]:
        score += 20
        if latest["momentum"] > 0:
            score += 20 if regime == "TREND_UP" else 10 # Dynamic Weight
        if latest["breakout_up"]:
            score += 20
    else:
        score += 20
        if latest["momentum"] < 0:
            score += 20 if regime == "TREND_DOWN" else 10 # Dynamic Weight
        if latest["breakout_down"]:
            score += 20

    # Volume spike (Scaled)
    if latest["volume_ratio"] > 2.0:
        score += 25
    elif latest["volume_ratio"] > 1.2:
        score += 10

    # Volatility expansion
    atr_mean = df["atr"].rolling(20).mean().iloc[-1]
    if latest["atr"] > (atr_mean * 1.1):
        score += 15

    # ADX trend strength (Scaled)
    if latest["trend_strength"] > 30:
        score += 25
    elif latest["trend_strength"] > 20:
        score += 10

    return min(score, 100)