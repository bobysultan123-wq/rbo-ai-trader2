import pandas as pd

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["EMA9"] = out["Close"].ewm(span=9, adjust=False).mean()
    out["EMA21"] = out["Close"].ewm(span=21, adjust=False).mean()
    delta = out["Close"].diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, 1e-10)
    out["RSI14"] = 100 - (100 / (1 + rs))
    return out.dropna()

def get_signal(df: pd.DataFrame) -> str:
    """BUY on bullish EMA crossover with RSI > 50; SELL on bearish crossover."""
    if len(df) < 2:
        return "HOLD"
    prev, cur = df.iloc[-2], df.iloc[-1]
    bullish_cross = prev["EMA9"] <= prev["EMA21"] and cur["EMA9"] > cur["EMA21"]
    bearish_cross = prev["EMA9"] >= prev["EMA21"] and cur["EMA9"] < cur["EMA21"]
    if bullish_cross and cur["RSI14"] > 50 and cur["Volume"] > 0:
        return "BUY"
    if bearish_cross:
        return "SELL"
    return "HOLD"
