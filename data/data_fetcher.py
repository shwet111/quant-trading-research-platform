from tvDatafeed import TvDatafeed, Interval
import yfinance as yf
import pandas as pd
import time
import datetime

# Initialization for TV
tv = TvDatafeed()

def fetch_data(symbol, exchange, interval, bars=2000):
    """
    Hybrid Fetcher: Routes to robust free sources based on market context.
    - NSE (India): Routing to yfinance for robust live intraday updates without rate limits.
    - OTHERS (Forex/MCX): Routing to TvDatafeed.
    """
    
    # Context Switch: Indian Market -> yfinance
    if exchange == "NSE":
        return _fetch_yfinance(symbol, interval, bars)
    else:
        return _fetch_tvdatafeed(symbol, exchange, interval, bars)

def _fetch_yfinance(symbol, interval, bars):
    """Robust fallback wrapper for Yahoo Finance."""
    print(f"[YFinance] Route active for {symbol}")
    
    # Map symbols from generic to yfinance tickers
    yf_symbol_map = {
        "NIFTY": "^NSEI",
        "BANKNIFTY": "^NSEBANK",
    }
    yf_ticker = yf_symbol_map.get(symbol, f"{symbol}.NS") # default to .NS suffix
    
    target_period = "60d" # Max intraday history limit on yfinance for 5m/15m
    if interval not in ["5m", "15m"]:
        target_period = "max"
        
    for attempt in range(3):
        try:
            df = yf.download(yf_ticker, period=target_period, interval=interval, progress=False)
            
            if df.empty:
                raise ValueError("No data returned from yfinance")
            
            # Reset index to make 'Datetime' or 'Date' a column
            df = df.reset_index()
            
            # Yfinance returns timezone localized datetime. TvDatafeed does too. Standardizing:
            if 'Datetime' in df.columns:
                df.rename(columns={'Datetime': 'datetime'}, inplace=True)
            elif 'Date' in df.columns:
                df.rename(columns={'Date': 'datetime'}, inplace=True)
                
            # Note: yfinance multi-index columns handling
            if isinstance(df.columns, pd.MultiIndex):
                # Flatten the multi-index by taking just the first level (Price column names)
                df.columns = df.columns.get_level_values(0)

            # Rename columns to lowercase exactly like tvDatafeed
            df.columns = [str(c).lower() for c in df.columns]
            
            df['symbol'] = symbol
            
            # Slice strictly to requested bars (yfinance returns all in the period)
            return df.tail(bars).reset_index(drop=True)
            
        except Exception as e:
            print(f"[YFinance] Data fetch failed (attempt {attempt+1}): {e}")
            time.sleep(2)
            
    raise Exception("Failed to fetch market data from YFinance after retries")


def _fetch_tvdatafeed(symbol, exchange, interval, bars):
    """Original TV Datafeed script"""
    print(f"[TvDatafeed] Route active for {symbol} ({exchange})")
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
            print(f"[TvDatafeed] Data fetch failed (attempt {attempt+1})")
            time.sleep(2)

    raise Exception("Failed to fetch market data from TvDatafeed after retries")