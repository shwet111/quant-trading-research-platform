from backtest.backtest_engine import run_backtest
from optimization.parameter_optimizer import optimize_parameters


def walk_forward_test(df, train_size=1000, test_size=500):

    results = []

    start = 0

    while start + train_size + test_size < len(df):

        train_data = df.iloc[start:start + train_size]
        test_data = df.iloc[start + train_size:start + train_size + test_size]

        best = optimize_parameters(train_data)

        results.append({
            "train_start": start,
            "best_params": best
        })

        start += test_size

    return results