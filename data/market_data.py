<<<<<<< HEAD
import yfinance as yf


def search_tickers(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """Find matching Yahoo Finance equity listings by company name or ticker."""
    query = query.strip()
    if not query:
        return []

    quotes = yf.Search(query, max_results=max_results, news_count=0).quotes or []
    results = []
    seen_symbols = set()
    for quote in quotes:
        symbol = quote.get("symbol")
        if not symbol or quote.get("quoteType") not in (None, "EQUITY"):
            continue

        symbol = str(symbol).strip().upper()
        if not symbol or symbol in seen_symbols:
            continue

        seen_symbols.add(symbol)
        results.append(
            {
                "symbol": symbol,
                "name": str(
                    quote.get("longname") or quote.get("shortname") or symbol
                ),
                "exchange": str(
                    quote.get("exchDisp") or quote.get("exchange") or "Exchange"
                ),
            }
        )
    return results


def get_history(ticker: str, period: str = "1y"):
    """Download historical OHLCV data. Examples: RELIANCE.NS, TCS.NS, AAPL."""
    data = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if data is None or data.empty:
        return data
    # yfinance may return a MultiIndex column index for a single ticker.
    if hasattr(data.columns, "nlevels") and data.columns.nlevels > 1:
        data.columns = data.columns.get_level_values(0)
    return data.dropna()

def get_company_info(ticker: str) -> dict:
    try:
        return yf.Ticker(ticker).info or {}
    except Exception:
        return {}
=======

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
>>>>>>> 172e047b894e8ffdb9a77e32ac8912f88b713545
