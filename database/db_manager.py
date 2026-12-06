import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "advisory.db"

def _connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS watchlist (
            ticker TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS paper_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT, side TEXT,
            quantity INTEGER, price REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

def save_watchlist(ticker: str):
    with _connect() as con:
        con.execute("INSERT OR IGNORE INTO watchlist(ticker) VALUES (?)", (ticker,))

def get_watchlist():
    with _connect() as con:
        return [row[0] for row in con.execute("SELECT ticker FROM watchlist ORDER BY ticker")]

def save_paper_trade(ticker: str, side: str, quantity: int, price: float):
    if side not in {"BUY", "SELL"} or quantity <= 0 or price <= 0:
        raise ValueError("Invalid paper trade")
    with _connect() as con:
        con.execute("INSERT INTO paper_trades(ticker, side, quantity, price) VALUES (?, ?, ?, ?)",
                    (ticker, side, quantity, price))

def get_paper_trades():
    with _connect() as con:
        return con.execute(
            "SELECT ticker, side, quantity, price, created_at FROM paper_trades ORDER BY id DESC"
        ).fetchall()
