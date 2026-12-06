
import pandas as pd


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()

    close = df["Close"]

    # Simple Moving Averages
    df["SMA_20"] = close.rolling(20).mean()
    df["SMA_50"] = close.rolling(50).mean()

    # RSI
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()

    rs = gain / loss.replace(0, float("nan"))
    df["RSI"] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()

    df["MACD"] = ema12 - ema26
    df["MACD_signal"] = df["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    # Daily Returns
    df["Daily_return"] = close.pct_change()

    return df
