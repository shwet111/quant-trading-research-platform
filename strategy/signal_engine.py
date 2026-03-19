from config import SIGNAL_SCORE_THRESHOLD


def generate_signal(score, df, trend_direction):

    threshold = 60

    if trend_direction and score >= threshold:
        return "BUY"
        
    if not trend_direction and score >= threshold:
        return "SELL"

    return "NO_TRADE"