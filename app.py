import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agents.advisory_agent import generate_advice
from analytics.indicators import add_indicators
from analytics.risk_analysis import calculate_risk
from data.market_data import get_company_info, get_history, search_tickers
from database.db_manager import (
    get_paper_trades,
    get_watchlist,
    init_db,
    save_paper_trade,
    save_watchlist,
)


st.set_page_config(
    page_title="AI Stock Advisory",
    page_icon=":material/trending_up:",
    layout="wide",
)
init_db()
st.session_state.setdefault("stock_search_results", [])

with st.sidebar:
    st.title("Market desk", icon=":material/finance:")
    st.caption("Personalized market research")

    with st.form("stock_lookup", border=False):
        search_query = st.text_input(
            "Company name or ticker",
            value="RELIANCE.NS",
            key="stock_search_query",
        )
        search_submitted = st.form_submit_button(
            "Find stocks",
            icon=":material/search:",
        )

    if search_submitted:
        if not search_query.strip():
            st.session_state.stock_search_results = []
            st.warning("Enter a company name or ticker to search.")
        else:
            try:
                with st.spinner("Searching Yahoo Finance..."):
                    st.session_state.stock_search_results = search_tickers(search_query)
                if st.session_state.stock_search_results:
                    st.session_state.stock_result_symbol = (
                        st.session_state.stock_search_results[0]["symbol"]
                    )
                else:
                    st.warning(
                        "No matching stock listings found. You can still analyze "
                        "a ticker by entering its Yahoo Finance symbol above."
                    )
            except Exception as exc:
                st.session_state.stock_search_results = []
                st.error(f"Could not search stock listings: {exc}")

    search_results = st.session_state.stock_search_results
    if search_results:
        result_labels = {
            result["symbol"]: (
                f'{result["symbol"]} — {result["name"]} ({result["exchange"]})'
            )
            for result in search_results
        }
        selected_ticker = st.selectbox(
            "Select a matching stock",
            options=list(result_labels),
            format_func=result_labels.get,
            key="stock_result_symbol",
        )
    else:
        selected_ticker = search_query.strip().upper()
        st.caption("Search by company name or enter a ticker directly.")

    with st.form("market_filters", border=False):
        st.subheader("Investor profile")
        risk_profile = st.selectbox("Risk tolerance", ["Low", "Medium", "High"])
        horizon = st.selectbox(
            "Investment horizon",
            ["Short-term", "Medium-term", "Long-term"],
        )
        budget = st.number_input(
            "Example investment budget (₹)",
            min_value=0,
            value=50000,
            step=5000,
        )

        st.subheader("Market filters")
        period = st.selectbox("Historical period", ["6mo", "1y", "2y", "5y"], index=1)
        analyze = st.form_submit_button(
            "Analyze stock",
            type="primary",
            icon=":material/search:",
        )

    st.caption("Market data can be delayed or incomplete.")

st.title("Market overview", icon=":material/monitoring:")
st.caption(
    "A focused view of price trends, risk, and profile-aware screening signals."
)

requested_ticker = selected_ticker.strip().upper()
if analyze or "analysis_data" not in st.session_state:
    try:
        raw = get_history(requested_ticker, period)
        if raw.empty:
            st.error(
                "No market data found. Check the ticker symbol "
                "(for example, RELIANCE.NS, TCS.NS, or INFY.NS)."
            )
            st.stop()
        st.session_state.analysis_data = add_indicators(raw)
        st.session_state.analysis_ticker = requested_ticker
    except Exception as exc:
        st.error(f"Could not load market data: {exc}")
        st.stop()

df = st.session_state.analysis_data
ticker = st.session_state.analysis_ticker
if requested_ticker != ticker:
    st.info(
        f"{requested_ticker} is selected. Choose Analyze stock to load its data.",
        icon=":material/info:",
    )
latest = df.iloc[-1]
info = get_company_info(ticker)
risk = calculate_risk(df)
advice = generate_advice(df, risk, risk_profile, horizon, budget)
company_name = info.get("longName") or ticker
latest_date = df.index[-1].strftime("%d %b %Y")

st.subheader(company_name)
st.caption(f"{ticker}  ·  Latest available close: {latest_date}")
company_summary = (info.get("longBusinessSummary") or "").strip()
if company_summary:
    with st.expander("About the company", icon=":material/business:"):
        st.write(company_summary[:700])

overview_tab, watchlist_tab, paper_trading_tab = st.tabs(
    ["Overview", "Watchlist", "Paper trading"]
)

with overview_tab:
    previous_close = float(df["Close"].iloc[-2]) if len(df) > 1 else None
    latest_close = float(latest["Close"])
    daily_change = (
        (latest_close / previous_close - 1) * 100
        if previous_close is not None and previous_close != 0
        else None
    )
    daily_delta = f"{daily_change:+.2f}%" if daily_change is not None else None
    period_high = float(df["Close"].tail(252).max())
    period_low = float(df["Close"].tail(252).min())
    rsi_value = latest["RSI"]

    metric_rows = [
        [
            ("Latest close", f"₹{latest_close:,.2f}", daily_delta),
            (
                "RSI (14)",
                f"{rsi_value:.1f}" if pd.notna(rsi_value) else "N/A",
                None,
            ),
        ],
        [
            ("Period high", f"₹{period_high:,.2f}", None),
            ("Period low", f"₹{period_low:,.2f}", None),
        ],
    ]
    for metric_row in metric_rows:
        for column, (label, value, delta) in zip(st.columns(2), metric_row):
            with column:
                with st.container(border=True):
                    st.metric(label, value, delta)
    st.caption(
        "Daily change compares the latest close with the previous session. "
        "Period highs and lows reflect the selected history."
    )

    with st.container(border=True):
        st.subheader("Price performance", icon=":material/show_chart:")
        st.caption("Candlesticks with 20-day and 50-day moving averages")
        fig = go.Figure()
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name="Price",
                increasing_line_color="#2dd4bf",
                decreasing_line_color="#fb7185",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["SMA_20"],
                name="SMA 20",
                line={"color": "#60a5fa", "width": 1.5},
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["SMA_50"],
                name="SMA 50",
                line={"color": "#fbbf24", "width": 1.5},
            )
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"color": "#cbd5e1"},
            height=440,
            margin={"l": 12, "r": 12, "t": 20, "b": 12},
            hovermode="x unified",
            legend={"orientation": "h", "y": 1.04, "x": 0},
            xaxis={
                "rangeslider": {"visible": False},
                "showgrid": False,
                "zeroline": False,
            },
            yaxis={
                "title": "Price (₹)",
                "side": "right",
                "gridcolor": "rgba(148, 163, 184, 0.14)",
                "zeroline": False,
            },
        )
        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            config={"displayModeBar": False},
            alt=f"{ticker} price history with 20-day and 50-day moving averages",
        )

    advisory_column, risk_column = st.columns(2)
    with advisory_column:
        with st.container(border=True):
            st.subheader("Personalized screening", icon=":material/psychology:")
            st.metric("Rule-based signal", advice["signal"])
            st.write(advice["summary"])
            st.caption(advice["suitability"])
            with st.expander("Signal details"):
                for reason in advice["reasons"]:
                    st.markdown(f"- {reason}")

    with risk_column:
        with st.container(border=True):
            st.subheader("Risk snapshot", icon=":material/shield:")
            st.caption(f"Historical risk category: {risk['risk_category']}")
            risk_metrics = st.columns(2)
            risk_metrics[0].metric(
                "Annualized volatility",
                f"{risk['annualized_volatility']:.2%}",
            )
            risk_metrics[1].metric("Maximum drawdown", f"{risk['max_drawdown']:.2%}")
            st.metric("Return over selected period", f"{risk['period_return']:.2%}")

    with st.expander("Recent market data"):
        recent_data = df.tail(15).sort_index(ascending=False)
        st.dataframe(
            recent_data,
            height=420,
            hide_index=False,
            column_config={
                "Open": st.column_config.NumberColumn("Open (₹)", format="₹%.2f"),
                "High": st.column_config.NumberColumn("High (₹)", format="₹%.2f"),
                "Low": st.column_config.NumberColumn("Low (₹)", format="₹%.2f"),
                "Close": st.column_config.NumberColumn("Close (₹)", format="₹%.2f"),
                "Volume": st.column_config.NumberColumn("Volume", format="localized"),
                "SMA_20": st.column_config.NumberColumn("SMA 20", format="₹%.2f"),
                "SMA_50": st.column_config.NumberColumn("SMA 50", format="₹%.2f"),
                "RSI": st.column_config.NumberColumn("RSI", format="%.1f"),
            },
            alt="Recent daily prices and technical indicators for the selected stock",
        )

with watchlist_tab:
    with st.container(border=True):
        st.subheader("Your watchlist", icon=":material/bookmark:")
        st.caption("Keep the tickers you want to follow in one place.")
        if st.button(
            f"Add {ticker} to watchlist",
            icon=":material/bookmark_add:",
            key="add_to_watchlist",
        ):
            save_watchlist(ticker)
            st.success(f"{ticker} added to your watchlist.")

        watchlist = get_watchlist()
        if watchlist:
            st.dataframe(
                pd.DataFrame({"Ticker": watchlist}),
                hide_index=True,
                alt="Tickers saved to your watchlist",
            )
        else:
            st.info(
                "Add the analyzed stock to start building your watchlist.",
                icon=":material/info:",
            )

with paper_trading_tab:
    with st.container(border=True):
        st.subheader("Paper trading simulator", icon=":material/receipt_long:")
        st.caption(
            "Record a simulated trade at the latest available close. "
            "No real order will be placed."
        )
        trade_columns = st.columns(3)
        with trade_columns[0]:
            trade_side = st.selectbox("Action", ["BUY", "SELL"])
        with trade_columns[1]:
            quantity = st.number_input("Quantity", min_value=1, value=1)
        with trade_columns[2]:
            st.metric(
                "Estimated order value",
                f"₹{quantity * latest_close:,.2f}",
            )

        if st.button(
            "Record paper trade",
            type="primary",
            icon=":material/add:",
            key="record_paper_trade",
        ):
            save_paper_trade(ticker, trade_side, int(quantity), latest_close)
            st.success("Paper trade recorded. No real order was placed.")

    trades = get_paper_trades()
    if trades:
        st.subheader("Recent simulated trades")
        trade_data = pd.DataFrame(
            trades,
            columns=["Ticker", "Side", "Quantity", "Price", "Created"],
        )
        st.dataframe(
            trade_data,
            hide_index=True,
            column_config={
                "Price": st.column_config.NumberColumn("Price (₹)", format="₹%.2f"),
                "Quantity": st.column_config.NumberColumn("Quantity", format="localized"),
            },
            alt="Recent simulated paper trades",
        )

st.caption(
    "Educational prototype only. Signals are rule-based demonstrations, not "
    "predictions or financial advice. Yahoo Finance data may be delayed, "
    "incomplete, or unavailable."
)
