
import numpy as np
import pandas as pd


def calculate_risk(data: pd.DataFrame) -> dict:
    """Calculate historical risk metrics from closing prices."""

    if data is None or "Close" not in data.columns:
        prices = pd.Series(dtype=float)
    else:
        prices = pd.to_numeric(data["Close"], errors="coerce").dropna()

    if len(prices) < 2 or (prices <= 0).any():
        return {
            "annualized_volatility": 0.0,
            "max_drawdown": 0.0,
            "period_return": 0.0,
            "risk_category": "Unknown",
            "annual_volatility_pct": 0.0,
            "max_drawdown_pct": 0.0,
            "period_return_pct": 0.0,
            "historical_risk_level": "Unknown",
        }

    # Daily returns
    returns = prices.pct_change().dropna()

    # Annualized volatility
    daily_volatility = returns.std()
    volatility = (
        float(daily_volatility * np.sqrt(252))
        if pd.notna(daily_volatility)
        else 0.0
    )

    # Maximum drawdown
    running_max = prices.cummax()
    drawdowns = prices / running_max - 1
    max_drawdown = float(drawdowns.min())

    # Total period return
    period_return = float(prices.iloc[-1] / prices.iloc[0] - 1)

    # Risk category
    if volatility >= 0.35:
        category = "High"
        risk_level = "Higher historical volatility"
    elif volatility >= 0.20:
        category = "Medium"
        risk_level = "Moderate historical volatility"
    else:
        category = "Low"
        risk_level = "Lower historical volatility"

    # Return both old and new key formats for compatibility
    return {
        "annualized_volatility": volatility,
        "max_drawdown": max_drawdown,
        "period_return": period_return,
        "risk_category": category,

        "annual_volatility_pct": round(volatility * 100, 2),
        "max_drawdown_pct": round(abs(max_drawdown) * 100, 2),
        "period_return_pct": round(period_return * 100, 2),
        "historical_risk_level": risk_level,
    }
