
import streamlit as st
import plotly.graph_objects as go

from data.market_data import get_stock_data
from analytics.indicators import calculate_indicators
from analytics.risk_analysis import (
    calculate_risk,
    personalize_analysis,
)


st.set_page_config(
    page_title="AI Stock Advisory",
    page_icon="📈",
    layout="wide",
)

st.title("AI Agent for Personalized Stock Trading")
st.caption(
    "Market analytics and educational risk assessment"
)

with st.sidebar:
    st.header("Analysis Settings")

    symbol = st.text_input(
        "Stock symbol",
        value="RELIANCE.NS",
    ).strip().upper()

    period = st.selectbox(
        "Historical period",
        ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
        index=3,
    )

    risk_profile = st.selectbox(
        "Risk tolerance",
        ["Low", "Moderate", "High"],
    )

    investment_horizon = st.selectbox(
        "Investment horizon",
        ["Short-term", "Medium-term", "Long-term"],
    )

    analyze = st.button(
        "Analyze Stock",
        type="primary",
        use_container_width=True,
    )

if analyze:
    if not symbol:
        st.error("Please enter a stock symbol.")
        st.stop()

    try:
        with st.spinner("Analyzing market data..."):
            data = get_stock_data(symbol, period)
            data = calculate_indicators(data)
            risk = calculate_risk(data)

        latest = data.iloc[-1]

        st.subheader(f"Analysis: {symbol}")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Latest Close",
            f"{latest['Close']:,.2f}",
        )

        if len(data) > 1:
            previous = data["Close"].iloc[-2]
            change = latest["Close"] - previous
            change_pct = change / previous * 100

            col2.metric(
                "Daily Change",
                f"{change:+.2f}",
                f"{change_pct:+.2f}%",
            )

        col3.metric(
            "Annualized Volatility",
            f"{risk['annual_volatility_pct']:.2f}%",
        )

        col4.metric(
            "Period Return",
            f"{risk['period_return_pct']:+.2f}%",
        )

        st.subheader("Historical Price Chart")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=data.index,
            y=data["Close"],
            name="Closing Price",
            mode="lines",
        ))

        fig.add_trace(go.Scatter(
            x=data.index,
            y=data["SMA_20"],
            name="20-day SMA",
            mode="lines",
        ))

        fig.add_trace(go.Scatter(
            x=data.index,
            y=data["SMA_50"],
            name="50-day SMA",
            mode="lines",
        ))

        fig.update_layout(
            template="plotly_dark",
            height=450,
            xaxis_title="Date",
            yaxis_title="Adjusted Price",
            hovermode="x unified",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Technical Indicators")

        a, b, c = st.columns(3)

        a.metric(
            "RSI (14)",
            f"{latest['RSI']:.2f}"
            if latest["RSI"] == latest["RSI"]
            else "Not available",
        )

        b.metric(
            "MACD",
            f"{latest['MACD']:.2f}"
            if latest["MACD"] == latest["MACD"]
            else "Not available",
        )

        c.metric(
            "MACD Signal",
            f"{latest['MACD_Signal']:.2f}"
            if latest["MACD_Signal"] == latest["MACD_Signal"]
            else "Not available",
        )

        st.subheader("Historical Risk Assessment")

        st.write(
            f"**Volatility classification:** "
            f"{risk['historical_risk_level']}"
        )

        st.metric(
            "Maximum Historical Drawdown",
            f"{risk['max_drawdown_pct']:.2f}%",
        )

        st.caption(
            "Volatility and drawdown describe historical price "
            "behavior. They do not predict future losses."
        )

        st.subheader("Personalized Educational Analysis")

        report = personalize_analysis(
            risk,
            risk_profile,
            investment_horizon,
        )

        st.write(report)

        st.subheader("Recent Market Data")
        st.dataframe(
            data.tail(10),
            use_container_width=True,
        )

        st.warning(
            "This application is an educational prototype, not "
            "a registered investment advisory service. It does "
            "not execute trades or guarantee returns."
        )

    except Exception as error:
        st.error(f"Analysis failed: {error}")

else:
    st.info(
        "Choose a stock, risk tolerance, and investment horizon, "
        "then click Analyze Stock."
    )
