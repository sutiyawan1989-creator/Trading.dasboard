import streamlit as st
import yfinance as yf
import pandas_ta as ta
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="IDX Personal Monitor",
    layout="wide"
)

# ==============================
# AUTO REFRESH 5 DETIK
# ==============================
st_autorefresh(interval=5 * 1000, key="refresh")

watchlist = ["BBCA.JK", "TLKM.JK", "ASII.JK"]

st.title("📊 IDX Personal Trading Monitor")

# ==============================
# SAFE DATA LOADER
# ==============================
@st.cache_data(ttl=4)
def load_data(ticker):
    try:
        df = yf.download(
            ticker,
            period="5d",
            interval="1m",
            progress=False,
            threads=False
        )
        return df
    except:
        return None

cols = st.columns(2)

for i, ticker in enumerate(watchlist):
    with cols[i % 2]:

        df = load_data(ticker)

        if df is None or df.empty or len(df) < 60:
            st.warning(f"Data belum siap: {ticker}")
            continue

        # ==============================
        # INDIKATOR
        # ==============================
        df['RSI'] = ta.rsi(df['Close'], length=14)
        df['EMA20'] = ta.ema(df['Close'], length=20)
        df['EMA50'] = ta.ema(df['Close'], length=50)

        current = df.iloc[-1]
        prev = df.iloc[-2]

        if current[['RSI', 'EMA20', 'EMA50']].isna().any():
            st.warning(f"Indikator belum siap: {ticker}")
            continue

        price = current['Close']
        diff = price - prev['Close']
        rsi = current['RSI']
        ema20 = current['EMA20']
        ema50 = current['EMA50']

        # ==============================
        # SIGNAL LOGIC
        # ==============================
        signal = "HOLD"

        if rsi < 35 and ema20 > ema50 and price > ema20:
            signal = "BUY"
        elif rsi > 65 and ema20 < ema50 and price < ema20:
            signal = "SELL"

        # ==============================
        # DISPLAY
        # ==============================
        with st.container(border=True):

            st.subheader(ticker)
            st.metric("Price", f"{price:.2f}", f"{diff:.2f}")

            if signal == "BUY":
                st.success("🟢 BUY SIGNAL")
            elif signal == "SELL":
                st.error("🔴 SELL SIGNAL")
            else:
                st.info("⚖️ HOLD")

            st.write(f"RSI: {rsi:.1f}")

            # Candlestick
            fig = go.Figure()

            fig.add_trace(go.Candlestick(
                x=df.index,
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name="Price"
            ))

            fig.add_trace(go.Scatter(
                x=df.index,
                y=df['EMA20'],
                line=dict(color='blue', width=1),
                name="EMA20"
            ))

            fig.add_trace(go.Scatter(
                x=df.index,
                y=df['EMA50'],
                line=dict(color='orange', width=1),
                name="EMA50"
            ))

            fig.update_layout(
                height=450,
                xaxis_rangeslider_visible=False,
                margin=dict(l=10, r=10, t=30, b=10)
            )

            st.plotly_chart(fig, use_container_width=True)
