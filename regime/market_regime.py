import pandas as pd

def detect_market_regime(df: pd.DataFrame) -> str:
    """
    Classifies the current market context based on the latest available data.
    Uses ADX for trend strength, ATR for volatility context, and EMA for bias.
    
    Returns one of: ["TREND_UP", "TREND_DOWN", "VOLATILE_CHOP", "NARROW_CHOP"]
    """
    if len(df) < 50:
        return "NARROW_CHOP" # Default to chop if insufficient data
        
    latest = df.iloc[-1]
    
    adx_value = latest.get("adx", 0.0)
    
    # Calculate an ATR simple moving average to determine if volatility is expanding
    atr_series = df["atr"]
    atr_mean = atr_series.rolling(20).mean().iloc[-1]
    current_atr = latest.get("atr", 0.0)
    
    volatility_is_high = current_atr > (atr_mean * 1.1)  # ATR is 10% above recent average
    
    price = latest["close"]
    ema50 = latest["ema50"]
    
    # --- Classification Logic ---
    
    # 1. ADX < 20 indicates no clear trend.
    if adx_value < 20:
        if volatility_is_high:
            # High volatility but no trend = explosive ranges / traps
            return "VOLATILE_CHOP"
        else:
            # Low volatility, no trend = tight sideways bleeding
            return "NARROW_CHOP"
            
    # 2. ADX >= 20 indicates a trend is present.
    elif adx_value >= 20:
        # Established Trend
        if price > ema50:
            return "TREND_UP"
        elif price <= ema50:
            return "TREND_DOWN"
            
    # 3. Transitional phase (ADX between 15 and 20)
    else:
        if volatility_is_high:
            return "VOLATILE_CHOP"
        else:
            # If starting to trend
            if price > ema50:
                return "TREND_UP"
            else:
                return "TREND_DOWN"
                
    return "NARROW_CHOP"
