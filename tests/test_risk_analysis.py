import pandas as pd
from analytics.risk_analysis import calculate_risk

def test_risk_report_has_expected_fields():
    prices = pd.Series([100, 102, 101, 104, 103, 106])
    df = pd.DataFrame({"Close": prices})
    result = calculate_risk(df)
    assert set(result) == {"annualized_volatility", "max_drawdown", "period_return", "risk_category"}
    assert result["period_return"] > 0

def test_empty_returns_are_handled():
    df = pd.DataFrame({"Close": [100]})
    result = calculate_risk(df)
    assert result["risk_category"] == "Unknown"
