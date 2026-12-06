<<<<<<< HEAD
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
=======

import pandas as pd
import pytest

from analytics.risk_analysis import (
    calculate_risk,
    personalize_analysis,
)


def test_risk_metrics():
    prices = pd.DataFrame({
        "Close": [100, 105, 110, 100, 115]
    })

    result = calculate_risk(prices)

    assert result["period_return_pct"] == 15.0
    assert result["max_drawdown_pct"] == pytest.approx(
        100 * (1 - 100 / 110)
    )
    assert result["annual_volatility_pct"] >= 0


def test_personalized_analysis():
    metrics = {
        "historical_risk_level": "Moderate historical volatility",
        "max_drawdown_pct": 12.5,
        "annual_volatility_pct": 20.0,
        "period_return_pct": 8.0,
    }

    report = personalize_analysis(
        metrics,
        "Moderate",
        "Long-term",
    )

    assert "historical" in report.lower()
    assert "diversification" in report.lower()


def test_invalid_profile():
    metrics = {
        "historical_risk_level": "Moderate historical volatility",
        "max_drawdown_pct": 12.5,
        "annual_volatility_pct": 20.0,
        "period_return_pct": 8.0,
    }

    with pytest.raises(ValueError):
        personalize_analysis(
            metrics,
            "Unknown",
            "Long-term",
        )
>>>>>>> 172e047b894e8ffdb9a77e32ac8912f88b713545
