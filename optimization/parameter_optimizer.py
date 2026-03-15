from backtest.backtest_engine import run_backtest
from strategy.signal_engine import generate_signal
from factors.factor_scoring import calculate_factor_score


def optimize_parameters(df):

    ema_values = [30, 50, 100]
    score_thresholds = [60, 65, 70, 75]

    best_result = None
    best_config = None

    for ema in ema_values:

        df["ema50"] = df["close"].ewm(span=ema).mean()

        for threshold in score_thresholds:

            def signal_function(data):

                score = calculate_factor_score(data)

                trend_direction = data.iloc[-1]["trend_direction"]

                if score >= threshold:
                    return generate_signal(score, data, trend_direction)

                return "NO_TRADE"

            results = run_backtest(df, signal_function)

            if best_result is None or results["final_capital"] > best_result:

                best_result = results["final_capital"]

                best_config = {
                    "ema": ema,
                    "threshold": threshold,
                    "capital": results["final_capital"]
                }

    return best_config