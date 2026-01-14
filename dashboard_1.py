import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.express as px
from fredapi import Fred
from datetime import datetime, timedelta

import os

os.chdir(r"C:\Users\reza9\OneDrive - Ball State University\CAPE\Website")

print(os.getcwd())

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="Global Markets & Macro Pulse",
    layout="wide"
)

REFRESH_SECONDS = 60
LOOKBACK_DAYS = 5

# -----------------------------
# AUTO REFRESH
# -----------------------------
st.markdown(
    f"""
    <meta http-equiv="refresh" content="{REFRESH_SECONDS}">
    """,
    unsafe_allow_html=True
)

# -----------------------------
# FRED API
# -----------------------------
fred = Fred(api_key="c1216160e3a421151559d39d4dea2b9b")

# -----------------------------
# TICKERS (FIXED)
# -----------------------------
indices = {
    "S&P 500 ETF": "SPY",
    "NASDAQ ETF": "QQQ",
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Walmart": "WMT"
}

# -----------------------------
# DATA DOWNLOAD (MULTIINDEX SAFE)
# -----------------------------
end = datetime.today()
start = end - timedelta(days=LOOKBACK_DAYS)

raw_prices = yf.download(
    list(indices.values()),
    start=start,
    end=end,
    auto_adjust=True,
    progress=False
)

# Extract Close prices safely from MultiIndex
price_data = raw_prices.xs("Close", axis=1, level=0)

# Latest daily returns (%)
returns = price_data.pct_change().iloc[-1] * 100
returns.index = indices.keys()

# -----------------------------
# MACRO DATA
# -----------------------------
vix_df = yf.download(
    "^VIX",
    period="5d",
    auto_adjust=True,
    progress=False
)

vix = float(vix_df["Close"].iloc[-1])


dxy_df = yf.download(
    "UUP",
    period="5d",
    auto_adjust=True,
    progress=False
)

dxy_proxy = (
    dxy_df["Close"]
    .pct_change()
    .iloc[-1]
    .item() * 100
)


y10 = float(fred.get_series("DGS10").iloc[-1])
y2  = float(fred.get_series("DGS2").iloc[-1])
yield_spread = y10 - y2


# -----------------------------
# LAYOUT
# -----------------------------
st.title("🌍 Global Markets & Macro Pulse")

# -----------------------------
# TOP METRICS
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("VIX", f"{vix:.2f}")
col2.metric("10Y–2Y Spread", f"{yield_spread:.2f}%")
col3.metric("USD (DXY Proxy)", f"{dxy_proxy:.2f}%")
col4.metric("Last Update", datetime.now().strftime("%H:%M:%S"))

# -----------------------------
# HEATMAP
# -----------------------------
heatmap_df = pd.DataFrame({
    "Index": returns.index,
    "Return (%)": returns.values
})

fig = px.imshow(
    heatmap_df.set_index("Index"),
    text_auto=".2f",
    color_continuous_scale="RdYlGn",
    title="Global Equity Index Returns (1-Day)"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# REGIME INTERPRETATION
# -----------------------------
st.subheader("📊 Macro Interpretation")

if vix < 20 and yield_spread > 0:
    st.success("🟢 Risk-On Environment")
elif vix > 30:
    st.error("🔴 Risk-Off / Stress Environment")
else:
    st.warning("🟡 Transitional / Mixed Signals")

# Run this in bash
# cd "C:\Users\reza9\OneDrive - Ball State University\CAPE\Website"
# streamlit run dashboard_1.py