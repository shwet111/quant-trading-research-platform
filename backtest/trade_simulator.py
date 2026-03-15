def simulate_trades(df, signal_function, initial_capital=5000):

    capital = initial_capital
    position = None

    trades = []
    equity_curve = [capital]

    trade_log = []
    trade_id = 1

    for i in range(50, len(df)):

        candle = df.iloc[i]
        price = candle["close"]
        atr = candle["atr"]
        current_time = candle["datetime"]

        # -------------------
        # ENTRY
        # -------------------
        if position is None:

            signal = signal_function(df.iloc[:i])

            if signal == "BUY":

                entry = price
                stop_loss = entry - (1.5 * atr)

                position = {
                    "type": "BUY",
                    "entry": entry,
                    "stop_loss": stop_loss,
                    "entry_time": current_time,
                    "entry_index": i
                }

            elif signal == "SELL":

                entry = price
                stop_loss = entry + (1.5 * atr)

                position = {
                    "type": "SELL",
                    "entry": entry,
                    "stop_loss": stop_loss,
                    "entry_time": current_time,
                    "entry_index": i
                }

        # -------------------
        # MANAGE TRADE
        # -------------------
        else:

            if position["type"] == "BUY":

                new_sl = price - (1.5 * atr)

                if new_sl > position["stop_loss"]:
                    position["stop_loss"] = new_sl

                if price <= position["stop_loss"]:

                    profit = price - position["entry"]
                    capital += profit

                    exit_time = current_time
                    duration = i - position["entry_index"]

                    trades.append(profit)

                    trade_log.append({
                        "trade_id": trade_id,
                        "type": "BUY",
                        "entry_price": position["entry"],
                        "exit_price": price,
                        "profit": profit,
                        "entry_time": position["entry_time"],
                        "exit_time": exit_time,
                        "duration_candles": duration
                    })

                    trade_id += 1
                    position = None

            elif position["type"] == "SELL":

                new_sl = price + (1.5 * atr)

                if new_sl < position["stop_loss"]:
                    position["stop_loss"] = new_sl

                if price >= position["stop_loss"]:

                    profit = position["entry"] - price
                    capital += profit

                    exit_time = current_time
                    duration = i - position["entry_index"]

                    trades.append(profit)

                    trade_log.append({
                        "trade_id": trade_id,
                        "type": "SELL",
                        "entry_price": position["entry"],
                        "exit_price": price,
                        "profit": profit,
                        "entry_time": position["entry_time"],
                        "exit_time": exit_time,
                        "duration_candles": duration
                    })

                    trade_id += 1
                    position = None

        equity_curve.append(capital)

    return trades, capital, equity_curve, trade_log