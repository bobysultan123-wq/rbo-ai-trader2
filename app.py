import streamlit as st
import pandas as pd
from datetime import datetime
from data_feed import fetch_15m_data
from strategy import add_indicators, get_signal
from paper_broker import PaperBroker

st.set_page_config(page_title="ArBo AI Trader", page_icon="📈", layout="centered")
st.title("🤖 ArBo AI Trader")
st.caption("15-minute EMA + RSI · Paper Trading only · No real orders")

broker = PaperBroker("arbo_paper.db")
symbols = {"Reliance": "RELIANCE.NS", "TCS": "TCS.NS", "Infosys": "INFY.NS",
           "HDFC Bank": "HDFCBANK.NS", "ICICI Bank": "ICICIBANK.NS",
           "ITC": "ITC.NS", "SBI": "SBIN.NS"}
choice = st.selectbox("Choose NSE stock", list(symbols.keys()))
symbol = symbols[choice]

col1, col2 = st.columns(2)
with col1:
    if st.button("Refresh market data", use_container_width=True):
        st.session_state["refresh"] = datetime.now().isoformat()
with col2:
    if st.button("Reset paper account", use_container_width=True):
        broker.reset()
        st.success("Paper account reset to ₹1,000.")
        st.rerun()

try:
    raw = fetch_15m_data(symbol)
    data = add_indicators(raw)
    signal = get_signal(data)
    last = data.iloc[-1]
    st.subheader("Market snapshot")
    a, b, c = st.columns(3)
    a.metric("Last closed price", f"₹{last['Close']:.2f}")
    b.metric("EMA 9", f"₹{last['EMA9']:.2f}")
    c.metric("RSI 14", f"{last['RSI14']:.1f}")
    st.info(f"Latest candle signal: **{signal}**")
    st.caption(f"Data timestamp: {data.index[-1]} · Source: Yahoo Finance via yfinance")

    if st.button("Run one paper-trading cycle", type="primary", use_container_width=True):
        result = broker.process_signal(symbol, float(last["Close"]), signal)
        st.success(result)
        st.rerun()

    chart = data[["Close", "EMA9", "EMA21"]].tail(80)
    st.line_chart(chart)
except Exception as e:
    st.error(f"Could not load market data: {e}")
    st.caption("Check your internet connection, market availability, or try again during NSE trading hours.")

account = broker.summary()
st.subheader("Paper account")
x, y, z = st.columns(3)
x.metric("Cash", f"₹{account['cash']:.2f}")
y.metric("Equity", f"₹{account['equity']:.2f}")
z.metric("Total P&L", f"₹{account['pnl']:.2f}")

st.caption("Risk settings: ₹10 planned risk/trade · ₹20 daily loss cap · 1% stop · 2% target. These are simulation settings, not a profit guarantee.")
st.subheader("Trade history")
trades = broker.trades()
if trades.empty:
    st.write("No paper trades yet.")
else:
    st.dataframe(trades, use_container_width=True, hide_index=True)
