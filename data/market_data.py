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
