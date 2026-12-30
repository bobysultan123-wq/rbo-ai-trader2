import yfinance as yf

def fetch_15m_data(symbol: str):
    """Fetch recent 15-minute candles. Yahoo data can be delayed or unavailable."""
    df = yf.download(symbol, period="5d", interval="15m", auto_adjust=True,
                     progress=False, threads=False)
    if df is None or df.empty:
        raise RuntimeError("No 15-minute candles returned.")
    # yfinance may return multi-index columns for a single ticker.
    if hasattr(df.columns, "nlevels") and df.columns.nlevels > 1:
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    # Ignore the newest candle because it may still be forming.
    if len(df) > 1:
        df = df.iloc[:-1]
    if len(df) < 30:
        raise RuntimeError("Not enough candles to calculate EMA/RSI.")
    return df
