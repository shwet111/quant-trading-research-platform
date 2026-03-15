from config import SIGNAL_SCORE_THRESHOLD


def generate_signal(score, df, trend_direction):

    threshold = 60

    if not trend_direction:
        return "NO_TRADE"

    if score >= threshold:
        return "BUY"

    return "NO_TRADE"