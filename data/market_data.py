
import yfinance as yf
import pandas as pd


def get_stock_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    """Fetch historical stock data."""
    ticker = yf.Ticker(symbol)
    data = ticker.history(period=period, auto_adjust=True)

    if data.empty:
        raise ValueError(
            f"No market data found for {symbol}. Check the symbol."
        )

    return data.dropna()
