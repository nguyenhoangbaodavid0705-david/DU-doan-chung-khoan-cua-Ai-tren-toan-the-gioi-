import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Stock AI Dashboard 2026", layout="wide")
st.title("📈 AI Stock Analysis Dashboard")
st.sidebar.header("Cấu hình dự án")

# --- 1. LẤY DỮ LIỆU (KHÔNG DÙNG CSV) ---
ticker = st.sidebar.text_input("Nhập mã cổ phiếu (e.g. AAPL, TSLA, VFS):", value="AAPL")
period = st.sidebar.selectbox("Khoảng thời gian:", ["1y", "2y", "5y", "max"])

@st.cache_data # Lưu nháp để không phải tải lại dữ liệu mỗi khi thao tác
def load_data(symbol, p):
    df = yf.download(symbol, period=p, auto_adjust=True)
    # Đảm bảo dữ liệu không bị rỗng
    if df.empty:
        return pd.DataFrame()
    return df

data = load_data(ticker, period)

if data.empty:
    st.error("Không tìm thấy dữ liệu cho mã cổ phiếu này. Vui lòng kiểm tra lại!")
    st.stop()

# --- 2. TÍNH TOÁN CHỈ BÁO (FEATURE ENGINEERING) ---
data['MA20'] = data['Close'].rolling(window=20).mean().fillna(0)
data['MA50'] = data['Close'].rolling(window=50).mean().fillna(0)

# --- 3. GIAO DIỆN DASHBOARD ---
col1, col2, col3 = st.columns(3)
current_price = float(data['Close'].iloc[-1])
prev_price = float(data['Close'].iloc[-2]) if len(data) > 1 else current_price
delta = ((current_price - prev_price) / prev_price * 100) if prev_price != 0 else 0

col1.metric(f"Giá {ticker}", f"${current_price:.2f}", f"{delta:.2f}%")
col2.metric("MA20", f"${data['MA20'].iloc[-1]:.2f}")
col3.metric("MA50", f"${data['MA50'].iloc[-1]:.2f}")

# --- 4. BIỂU ĐỒ TƯƠNG TÁC (PLOTLY) ---
st.subheader(f"Biểu đồ kỹ thuật của {ticker}")
fig = go.Figure()
fig.add_trace(go.Candlestick(x=data.index, open=data['Open'], high=data['High'], 
                low=data['Low'], close=data['Close'], name="Nến Nhật"))
fig.add_trace(go.Scatter(x=data.index, y=data['MA20'], line=dict(color='orange'), name="MA20"))
fig.add_trace(go.Scatter(x=data.index, y=data['MA50'], line=dict(color='blue'), name="MA50"))

st.plotly_chart(fig, use_container_width=True)

# --- 5. HIỂN THỊ DỮ LIỆU THÔ ---
if st.checkbox("Xem dữ liệu chi tiết (Raw Data)"):
    st.write(data.tail(10))