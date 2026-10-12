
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
