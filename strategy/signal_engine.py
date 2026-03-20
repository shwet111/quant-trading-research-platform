from config import SIGNAL_SCORE_THRESHOLD
from regime.market_regime import detect_market_regime

def generate_signal(score, df, trend_direction):
    
    # 1. Classify the Market Context
    regime = detect_market_regime(df)
    
    # 2. Hard block against bad regimes (Noise Filter)
    if regime in ["VOLATILE_CHOP", "NARROW_CHOP"]:
        return "NO_TRADE"

    # 3. Adaptive Thresholds
    threshold = 60
    
    # 4. Strict Alignment Validation (Trend + Regime + Score)
    if trend_direction and score >= threshold and regime == "TREND_UP":
        return "BUY"
        
    if not trend_direction and score >= threshold and regime == "TREND_DOWN":
        return "SELL"

    return "NO_TRADE"