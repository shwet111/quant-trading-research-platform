from tvDatafeed import TvDatafeed, Interval
import time

tv = TvDatafeed()


def fetch_data(symbol, exchange, interval, bars=2000):

    interval_map = {
        "5m": Interval.in_5_minute,
        "15m": Interval.in_15_minute
    }

    for attempt in range(3):

        try:

            data = tv.get_hist(
                symbol=symbol,
                exchange=exchange,
                interval=interval_map[interval],
                n_bars=bars
            )

            if data is None:
                raise ValueError("No data returned from TradingView")

            data = data.reset_index()

            return data

        except Exception as e:

            print(f"Data fetch failed (attempt {attempt+1})")

            time.sleep(2)

    raise Exception("Failed to fetch market data after retries")