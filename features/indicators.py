import pandas_ta as ta


def add_indicators(df):

    df["ema20"] = ta.ema(df["close"], length=20)
    df["ema50"] = ta.ema(df["close"], length=50)

    df["rsi"] = ta.rsi(df["close"], length=14)

    df["atr"] = ta.atr(df["high"], df["low"], df["close"], length=14)

    df["adx"] = ta.adx(df["high"], df["low"], df["close"])["ADX_14"]

    df["volume_ma"] = df["volume"].rolling(20).mean()

    return df