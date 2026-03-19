def generate_features(df):

    df["trend_direction"] = df["close"] > df["ema50"]

    df["volume_ratio"] = df["volume"] / df["volume_ma"]

    df["momentum"] = df["close"] - df["close"].shift(5)

    df["breakout_up"] = df["high"] > df["high"].shift(1)
    df["breakout_down"] = df["low"] < df["low"].shift(1)

    df["trend_strength"] = df["adx"]

    return df