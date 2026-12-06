<<<<<<< HEAD
import pandas as pd

def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()
    close = df["Close"]
    df["SMA_20"] = close.rolling(20).mean()
    df["SMA_50"] = close.rolling(50).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    df["RSI"] = 100 - (100 / (1 + rs))
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["MACD_signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["Daily_return"] = close.pct_change()
    return df
=======

import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD


def calculate_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate technical indicators from historical prices."""
    result = data.copy()

    result["SMA_20"] = result["Close"].rolling(20).mean()
    result["SMA_50"] = result["Close"].rolling(50).mean()

    result["RSI"] = RSIIndicator(
        close=result["Close"], window=14
    ).rsi()

    macd = MACD(close=result["Close"])
    result["MACD"] = macd.macd()
    result["MACD_Signal"] = macd.macd_signal()

    return result
>>>>>>> 172e047b894e8ffdb9a77e32ac8912f88b713545
