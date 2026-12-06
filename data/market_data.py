
import yfinance as yf


def search_tickers(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """Search Yahoo Finance for matching stock tickers."""

    query = query.strip()

    if not query:
        return []

    try:
        quotes = yf.Search(
            query,
            max_results=max_results,
            news_count=0
        ).quotes or []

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

            results.append({
                "symbol": symbol,
                "name": str(
                    quote.get("longname")
                    or quote.get("shortname")
                    or symbol
                ),
                "exchange": str(
                    quote.get("exchDisp")
                    or quote.get("exchange")
                    or "Exchange"
                ),
            })

        return results

    except Exception:
        return []


def get_history(ticker: str, period: str = "1y"):
    """Download historical stock price data."""

    data = yf.download(
        ticker,
        period=period,
        auto_adjust=True,
        progress=False
    )

    if data is None or data.empty:
        return data

    # Handle Yahoo Finance MultiIndex columns
    if data.columns.nlevels > 1:
        data.columns = data.columns.get_level_values(0)

    return data.dropna()


def get_company_info(ticker: str) -> dict:
    """Fetch company information."""

    try:
        return yf.Ticker(ticker).info or {}

    except Exception:
        return {}
