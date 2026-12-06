def generate_advice(df, risk, risk_profile: str, horizon: str, budget: float) -> dict:
    """Transparent rule-based advisory agent; it does not place real orders."""
    last = df.iloc[-1]
    close = float(last["Close"])
    sma20 = last["SMA_20"]
    sma50 = last["SMA_50"]
    rsi = last["RSI"]
    reasons = []
    score = 0

    if sma20 == sma20 and sma50 == sma50:
        if close > sma20 > sma50:
            score += 2
            reasons.append("Price is above the 20-day and 50-day averages (positive trend filter).")
        elif close < sma20 < sma50:
            score -= 2
            reasons.append("Price is below the 20-day and 50-day averages (negative trend filter).")
        else:
            reasons.append("Moving averages do not show a clear aligned trend.")
    if rsi == rsi:
        if rsi < 30:
            score += 1
            reasons.append("RSI is below 30; this can indicate oversold conditions, not a guaranteed rebound.")
        elif rsi > 70:
            score -= 1
            reasons.append("RSI is above 70; this can indicate overbought conditions.")
        else:
            reasons.append("RSI is between 30 and 70.")
    if risk_profile == "Low" and risk["risk_category"] == "High":
        score -= 2
        reasons.append("Historical volatility is high for a low-risk profile.")
    elif risk_profile == "High" and risk["risk_category"] == "Low":
        reasons.append("Historical volatility is relatively low; consider whether this matches your return expectations.")

    signal = "WATCH"
    if score >= 2:
        signal = "POSITIVE SETUP"
    elif score <= -2:
        signal = "CAUTION"

    fit = {
        "Short-term": "Short horizons can be sensitive to sudden price moves and transaction costs.",
        "Medium-term": "Review the business, valuation, and upcoming events alongside these technical indicators.",
        "Long-term": "For long horizons, fundamentals, diversification, and periodic review matter more than a single technical signal.",
    }.get(horizon, "")
    suitability = f"Profile check: {risk_profile} risk tolerance. {fit} Budget entered: ₹{budget:,.0f}. This app does not calculate a recommended allocation."
    return {
        "signal": signal,
        "summary": f"Rule-based score: {score}. Current close: ₹{close:,.2f}. This is a screening result, not a buy/sell instruction.",
        "reasons": reasons or ["Insufficient indicator history."],
        "suitability": suitability,
    }
