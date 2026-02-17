import streamlit as st
import yfinance as yf
import pandas_ta as ta
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

st_autorefresh(interval=60 * 1000, key="datarefresh")

watchlist = ["BBCA.JK", "TLKM.JK", "ASII.JK", "AAPL", "BTC-USD"]

st.title("📊 Real-Time Trading Signal Dashboard")

@st.cache_data(ttl=55)
def load_data(ticker):
    return yf.download(ticker, period="5d", interval="15m", progress=False)

cols = st.columns(2)

for i, ticker in enumerate(watchlist):
    with cols[i % 2]:
        try:
            df = load_data(ticker)

            if not df.empty:

                # === INDICATORS ===
                df['RSI'] = ta.rsi(df['Close'], length=14)
                df['EMA20'] = ta.ema(df['Close'], length=20)
                df['EMA50'] = ta.ema(df['Close'], length=50)

                current = df.iloc[-1]
                prev = df.iloc[-2]

                price = current['Close']
                price_diff = current['Close'] - prev['Close']
                rsi = current['RSI']
                ema20 = current['EMA20']
                ema50 = current['EMA50']

                # === SIGNAL LOGIC ===
                signal = "HOLD"

                if rsi < 35 and ema20 > ema50 and price > ema20:
                    signal = "BUY"
                elif rsi > 65 and ema20 < ema50 and price < ema20:
                    signal = "SELL"

                with st.container(border=True):
                    st.subheader(ticker)
                    st.metric("Price", f"{price:.2f}", f"{price_diff:.2f}")

                    # SIGNAL DISPLAY
                    if signal == "BUY":
                        st.success(f"🟢 BUY SIGNAL")
                    elif signal == "SELL":
                        st.error(f"🔴 SELL SIGNAL")
                    else:
                        st.info("⚖️ HOLD")

                    st.write(f"RSI: {rsi:.1f}")

                    # === CANDLESTICK + EMA ===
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
                        name="EMA 20"
                    ))

                    fig.add_trace(go.Scatter(
                        x=df.index,
                        y=df['EMA50'],
                        line=dict(color='orange', width=1),
                        name="EMA 50"
                    ))

                    fig.update_layout(
                        height=450,
                        xaxis_rangeslider_visible=False,
                        margin=dict(l=10, r=10, t=30, b=10)
                    )

                    st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"Gagal memuat {ticker}")
