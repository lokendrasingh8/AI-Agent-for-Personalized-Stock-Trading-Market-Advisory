<<<<<<< HEAD
import numpy as np
import pandas as pd

def calculate_risk(data: pd.DataFrame) -> dict:
    returns = data["Close"].pct_change().dropna()
    if returns.empty:
        return {"annualized_volatility": 0.0, "max_drawdown": 0.0, "period_return": 0.0, "risk_category": "Unknown"}
    volatility = float(returns.std() * np.sqrt(252))
    wealth = (1 + returns).cumprod()
    drawdown = wealth / wealth.cummax() - 1
    period_return = float(data["Close"].iloc[-1] / data["Close"].iloc[0] - 1)
    category = "High" if volatility >= 0.35 else "Medium" if volatility >= 0.20 else "Low"
    return {
        "annualized_volatility": volatility,
        "max_drawdown": float(drawdown.min()),
        "period_return": period_return,
        "risk_category": category,
    }
=======

import numpy as np
import pandas as pd


def calculate_risk(data: pd.DataFrame) -> dict:
    """Calculate historical risk metrics from adjusted closing prices."""

    if "Close" not in data.columns or len(data) < 2:
        raise ValueError("At least two closing prices are required.")

    prices = data["Close"].dropna()

    if len(prices) < 2 or (prices <= 0).any():
        raise ValueError("Valid positive closing prices are required.")

    returns = prices.pct_change().dropna()

    daily_volatility = returns.std()
    annual_volatility = (
        daily_volatility * np.sqrt(252)
        if pd.notna(daily_volatility)
        else 0.0
    )

    running_max = prices.cummax()
    drawdowns = prices / running_max - 1
    max_drawdown = abs(float(drawdowns.min()))

    total_return = float(prices.iloc[-1] / prices.iloc[0] - 1)

    volatility_pct = float(annual_volatility * 100)
    drawdown_pct = max_drawdown * 100

    if volatility_pct < 15:
        risk_level = "Lower historical volatility"
    elif volatility_pct < 30:
        risk_level = "Moderate historical volatility"
    else:
        risk_level = "Higher historical volatility"

    return {
        "annual_volatility_pct": round(volatility_pct, 2),
        "max_drawdown_pct": round(drawdown_pct, 2),
        "period_return_pct": round(total_return * 100, 2),
        "historical_risk_level": risk_level,
    }


def personalize_analysis(
    risk_metrics: dict,
    risk_profile: str,
    investment_horizon: str,
) -> str:
    """Generate educational guidance from calculated metrics."""

    profile_guidance = {
        "Low": (
            "Prioritize capital preservation, diversification, "
            "and understanding potential losses."
        ),
        "Moderate": (
            "Compare potential returns with historical volatility, "
            "drawdowns, and diversification."
        ),
        "High": (
            "Higher risk tolerance does not remove the possibility "
            "of substantial losses. Review position sizing and exposure."
        ),
    }

    horizon_guidance = {
        "Short-term": (
            "Short-term price movements can be unpredictable, "
            "and transaction costs can affect results."
        ),
        "Medium-term": (
            "Monitor changing market conditions and periodically "
            "review whether the investment thesis remains valid."
        ),
        "Long-term": (
            "Consider diversification, long-term objectives, "
            "and your ability to tolerate temporary losses."
        ),
    }

    if risk_profile not in profile_guidance:
        raise ValueError("Select Low, Moderate, or High risk.")

    if investment_horizon not in horizon_guidance:
        raise ValueError("Select a valid investment horizon.")

    return (
        f"Historical assessment: "
        f"{risk_metrics['historical_risk_level']}.\n\n"
        f"Your profile: {profile_guidance[risk_profile]}\n\n"
        f"Your horizon: {horizon_guidance[investment_horizon]}\n\n"
        f"Historical maximum drawdown: "
        f"{risk_metrics['max_drawdown_pct']:.2f}%.\n"
        "These are historical measurements, not predictions or "
        "personalized instructions to buy or sell."
    )
>>>>>>> 172e047b894e8ffdb9a77e32ac8912f88b713545
