import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.express as px
from fredapi import Fred
from datetime import datetime, timedelta
import os

# -----------------------------
# SAFE WORKING DIRECTORY
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

st.write("RUNNING UPDATED VERSION — NO to_frame()")

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(
    page_title="Global Markets & Macro Pulse",
    layout="wide"
)

REFRESH_SECONDS = 180
LOOKBACK_DAYS = 10

# -----------------------------
# AUTO REFRESH
# -----------------------------
st.markdown(
    f"""<meta http-equiv="refresh" content="{REFRESH_SECONDS}">""",
    unsafe_allow_html=True
)

# -----------------------------
# FRED API
# -----------------------------
fred = Fred(api_key="c1216160e3a421151559d39d4dea2b9b")

# -----------------------------
# GLOBAL EQUITY UNIVERSE
# -----------------------------
equities = {
    "S&P 500": "SPY",
    "NASDAQ": "QQQ",
    "Europe (STOXX 600)": "FEZ",
    "Japan (Nikkei)": "EWJ",
    "UK (FTSE)": "EWU",
    "Emerging Mkts": "EEM",
    "China": "FXI"
}

# -----------------------------
# DOWNLOAD PRICES
# -----------------------------
end = datetime.today()
start = end - timedelta(days=LOOKBACK_DAYS)

prices_raw = yf.download(
    list(equities.values()),
    start=start,
    end=end,
    auto_adjust=True,
    progress=False
)

prices = prices_raw.xs("Close", axis=1, level=0)

# -----------------------------
# RETURNS
# -----------------------------
daily_returns = prices.pct_change() * 100
latest_returns = daily_returns.iloc[-1]
latest_returns.index = equities.keys()

# -----------------------------
# MACRO DATA (VIX — FINAL FIX)
# -----------------------------
vix_raw = yf.download(
    "^VIX",
    period="30d",
    auto_adjust=True,
    progress=False
)

# Flatten MultiIndex safely
vix_df = vix_raw.loc[:, ["Close"]].copy()
vix_df.columns = ["VIX"]

# 🔑 CRITICAL: remove any remaining column levels
vix_df = vix_df.reset_index().set_index("Date")

vix = float(vix_df["VIX"].iloc[-1])


dxy_proxy = float(
    yf.download("UUP", period="5d", auto_adjust=True, progress=False)["Close"]
    .pct_change()
    .iloc[-1] * 100
)

y10 = float(fred.get_series("DGS10").iloc[-1])
y2  = float(fred.get_series("DGS2").iloc[-1])
yield_spread = y10 - y2

# -----------------------------
# TITLE
# -----------------------------
st.title("🌍 Global Markets & Macro Pulse")

# -----------------------------
# TOP METRICS
# -----------------------------
m1, m2, m3, m4 = st.columns(4)
m1.metric("VIX", f"{vix:.2f}")
m2.metric("10Y–2Y Spread", f"{yield_spread:.2f}%")
m3.metric("USD (DXY Proxy)", f"{dxy_proxy:.2f}%")
m4.metric("Last Update", datetime.now().strftime("%H:%M:%S"))

st.divider()

# =============================
# HEATMAP + VIX (SIDE-BY-SIDE)
# =============================
left_col, right_col = st.columns([2, 1])

# ---- Heatmap (Left)
with left_col:
    st.subheader("🌐 Global Equity Returns (1-Day)")

    heatmap_df = pd.DataFrame({
        "Market": latest_returns.index,
        "Return (%)": latest_returns.values
    })

    fig_heat = px.imshow(
        heatmap_df.set_index("Market"),
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        aspect="auto"
    )

    st.plotly_chart(fig_heat, use_container_width=True)

# ---- VIX Chart (Right)
with right_col:
    st.subheader("📉 VIX (Last 30 Days)")

    fig_vix = px.line(
        vix_df,
        y="VIX",
        labels={"VIX": "VIX Level", "index": "Date"}
    )

    fig_vix.update_layout(
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig_vix, use_container_width=True)

# =============================
# ROLLING PERFORMANCE CHART
# =============================
st.subheader("📈 Global Equity Performance (Last 10 Days)")

perf_df = (prices / prices.iloc[0] - 1) * 100
perf_df.columns = equities.keys()

fig_line = px.line(
    perf_df,
    labels={"value": "Cumulative Return (%)", "index": "Date"}
)

st.plotly_chart(fig_line, use_container_width=True)

# =============================
# MACRO INTERPRETATION
# =============================
st.subheader("📊 Macro Interpretation")

if vix < 20 and yield_spread > 0 and dxy_proxy < 0:
    st.success("🟢 Global Risk-On Environment")
elif vix > 30 or yield_spread < 0:
    st.error("🔴 Risk-Off / Stress Regime")
else:
    st.warning("🟡 Mixed / Transitional Signals")

# -----------------------------
# FOOTER
# -----------------------------
st.caption("Data: Yahoo Finance, FRED | Updated automatically every 3 minutes")



# cd "C:\Users\reza9\OneDrive - Ball State University\CAPE\Website"
# streamlit run dashboard_1a.py