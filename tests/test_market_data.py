from data import market_data


def test_search_tickers_returns_unique_equity_listings(monkeypatch):
    calls = []

    class FakeSearch:
        def __init__(self, query, max_results, news_count):
            calls.append((query, max_results, news_count))
            self.quotes = [
                {
                    "symbol": "aapl",
                    "longname": "Apple Inc.",
                    "exchDisp": "NASDAQ",
                    "quoteType": "EQUITY",
                },
                {"symbol": "AAPL", "shortname": "Apple", "quoteType": "EQUITY"},
                {"symbol": "BND", "shortname": "Bond fund", "quoteType": "ETF"},
            ]

    monkeypatch.setattr(market_data.yf, "Search", FakeSearch)

    results = market_data.search_tickers("  apple  ", max_results=5)

    assert calls == [("apple", 5, 0)]
    assert results == [
        {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ"}
    ]


def test_search_tickers_skips_api_for_blank_query(monkeypatch):
    def unexpected_search(*args, **kwargs):
        raise AssertionError("Search should not run for a blank query")

    monkeypatch.setattr(market_data.yf, "Search", unexpected_search)

    assert market_data.search_tickers("  ") == []
