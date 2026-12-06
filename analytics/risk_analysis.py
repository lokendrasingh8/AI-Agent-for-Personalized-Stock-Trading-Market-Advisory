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
