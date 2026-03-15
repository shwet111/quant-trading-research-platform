def detect_regime(df):

    latest = df.iloc[-1]

    if latest["atr"] > df["atr"].rolling(20).mean().iloc[-1]:
        return "high_volatility"

    return "normal"