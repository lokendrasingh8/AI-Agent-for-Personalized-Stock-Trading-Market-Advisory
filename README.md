# AI Agent for Personalized Stock Trading & Market Advisory

A B.Tech major-project MVP for market-data analysis, technical indicators, risk measurement, profile-aware explanations, watchlists, and paper trading.

## Features
- Yahoo Finance company/ticker search and historical OHLCV data
- SMA 20/50, RSI 14, MACD
- Annualized volatility, maximum drawdown, period return
- Transparent rule-based advisory agent personalized by risk tolerance and horizon
- SQLite watchlist and paper-trade log
- Streamlit market dashboard with themed KPIs, price charts, risk insights, and dedicated watchlist and paper-trading views
- pytest tests

## Setup (Windows PowerShell)
```powershell
cd AI-Agent-for-Personalized-Stock-Trading-Market-Advisory
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Run tests
```powershell
python -m pytest -v
```

## Example tickers
- NSE: `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, `HDFCBANK.NS`
- US: `AAPL`, `MSFT`, `NVDA`

## Architecture
Streamlit UI -> market data service -> indicator/risk analytics -> advisory agent -> SQLite persistence.

## Important limitations
This is an educational prototype. Yahoo Finance data can be delayed, incomplete, or unavailable. The rule-based signal is not a forecast and is not financial advice. No real brokerage integration or live order execution is included. Paper trades are simulated records only.
