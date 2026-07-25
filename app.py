import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import os
import subprocess

# Check if the SQLite database file exists; if not, run database.py to create and populate it
if not os.path.exists("stocks.db"):  # Replace "stocks.db" with whatever your database file is named
    import database
# Page Configuration
st.set_page_config(
    page_title="FinPulse Pro | Market Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sector Mapping Dictionary
SECTORS = {
    "RELIANCE.NS": "Energy", "TCS.NS": "IT Services", "HDFCBANK.NS": "Banking",
    "INFY.NS": "IT Services", "ICICIBANK.NS": "Banking", "BHARTIARTL.NS": "Telecom",
    "SBIN.NS": "Banking", "ITC.NS": "FMCG", "HINDUNILVR.NS": "FMCG",
    "LTIM.NS": "IT Services", "TATAMOTORS.NS": "Auto", "SUNPHARMA.NS": "Pharma",
    "MARUTI.NS": "Auto", "HCLTECH.NS": "IT Services", "KOTAKBANK.NS": "Banking",
    "NTPC.NS": "Utilities", "AXISBANK.NS": "Banking", "TITAN.NS": "Consumer Goods",
    "ADANIENT.NS": "Conglomerate", "GRAVITA.NS": "Industrial Recycling"
}

# Custom Dark Theme CSS
st.markdown("""
<style>
    /* Main Dark Background */
    .stApp {
        background-color: #0E1117;
        color: #E0E6ED;
    }
    /* Metric Card Glassmorphism */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    div[data-testid="stMetricValue"] {
        font-size: 26px;
        font-weight: 700;
        color: #00E676;
    }
    /* Hero Banner Header */
    .hero-banner {
        background: linear-gradient(135deg, #0F2027 0%, #203A43 50%, #2C5364 100%);
        padding: 22px 28px;
        border-radius: 12px;
        color: white;
        margin-bottom: 25px;
        border: 1px solid rgba(0, 230, 118, 0.3);
    }
    .hero-banner h1 {
        color: #00E676 !important;
        margin: 0;
        font-size: 30px;
        font-weight: 800;
        letter-spacing: 0.5px;
    }
    .hero-banner p {
        color: #B0BEC5;
        margin: 6px 0 0 0;
        font-size: 14px;
    }
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1A1F2C;
        border-radius: 6px;
        color: #B0BEC5;
        padding: 8px 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #00E676 !important;
        color: #0E1117 !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def get_db_connection():
    return sqlite3.connect("finpulse.db")

conn = get_db_connection()

# Load and Enrich Data
stocks_df = pd.read_sql("SELECT * FROM stocks", conn)
stocks_df['sector'] = stocks_df['ticker'].map(SECTORS).fillna("Other")

history_df = pd.read_sql("SELECT * FROM price_history", conn)
history_df['date'] = pd.to_datetime(history_df['date'])

# Hero Banner
st.markdown("""
<div class="hero-banner">
    <h1>⚡ FinPulse Pro Terminal</h1>
    <p>Institutional Market Intelligence & Technical Analytics for Top 20 NSE Listed Companies</p>
</div>
""", unsafe_allow_html=True)

# --- SCROLLING TICKER TAPE ---
ticker_str = ""
for _, row in stocks_df.iterrows():
    symbol = row['ticker'].replace('.NS', '')
    ticker_str += f"<b>{symbol}</b>: ₹{row['price']:,.2f} &nbsp;&nbsp;•&nbsp;&nbsp; "

st.markdown(f"""
<div style="background-color: #0E1117; border-top: 1px solid #1A1F2C; border-bottom: 1px solid #1A1F2C; padding: 8px 0; margin-bottom: 25px;">
    <marquee direction="left" scrollamount="6" style="color: #00E676; font-family: monospace; font-size: 15px;">
        {ticker_str}
    </marquee>
</div>
""", unsafe_allow_html=True)

# Sidebar Controls
st.sidebar.title("⚡ Terminal Controls")
st.sidebar.markdown("---")

total_mcap = stocks_df['market_cap'].sum()
avg_pe = stocks_df[stocks_df['pe_ratio'] > 0]['pe_ratio'].mean()
top_stock = stocks_df.loc[stocks_df['market_cap'].idxmax()]

st.sidebar.subheader("🌐 Macro Stats")
st.sidebar.metric("Total Market Cap", f"₹{total_mcap:,.0f} Cr")
st.sidebar.metric("Market Avg P/E", f"{avg_pe:.2f}x")
st.sidebar.metric("Dominant Ticker", top_stock['ticker'], f"₹{top_stock['market_cap']:,.0f} Cr")

st.sidebar.markdown("---")
st.sidebar.caption("Author: Pratyaksh Nandkeolyar | SoFI Core Induction")

# Dashboard Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Technical Deep Dive", 
    "🏬 Sector Analytics", 
    "📊 Valuation Heatmap", 
    "🔍 Advanced Screener"
])

# --- TAB 1: TECHNICAL DEEP DIVE ---
with tab1:
    col_sel, col_mode = st.columns([1, 1])
    with col_sel:
        ticker_list = stocks_df['ticker'].tolist()
        default_idx = ticker_list.index("GRAVITA.NS") if "GRAVITA.NS" in ticker_list else 0
        selected_ticker = st.selectbox("🎯 Target Ticker", ticker_list, index=default_idx)
    with col_mode:
        show_ma = st.checkbox("Overlay 20-Day & 50-Day Moving Averages", value=True)

    stock_info = stocks_df[stocks_df['ticker'] == selected_ticker].iloc[0]
    stock_hist = history_df[history_df['ticker'] == selected_ticker].sort_values('date').copy()

    # Calculate Moving Averages
    stock_hist['SMA_20'] = stock_hist['close_price'].rolling(window=20).mean()
    stock_hist['SMA_50'] = stock_hist['close_price'].rolling(window=50).mean()

    # Performance
    pct_change = 0.0
    # Drop missing values to prevent NaN calculations
    valid_hist = stock_hist.dropna(subset=['close_price']) 
    
    if len(valid_hist) > 1:
        start_p = valid_hist.iloc[0]['close_price']
        end_p = valid_hist.iloc[-1]['close_price']
        if pd.notna(start_p) and start_p > 0:
            pct_change = ((end_p - start_p) / start_p) * 100
            
    # Final safety check so it never displays "nan"
    if pd.isna(pct_change):
        pct_change = 0.0

    # Key Metrics Cards
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Stock Price", f"₹{stock_info['price']:,.2f}", f"{pct_change:+.2f}% 1Y")
    c2.metric("Market Cap", f"₹{stock_info['market_cap']:,.2f} Cr")
    c3.metric("P/E Ratio", f"{stock_info['pe_ratio']:.2f}x" if stock_info['pe_ratio'] > 0 else "N/A")
    c4.metric("Sector", stock_info['sector'])

    st.markdown("### Technical Price Chart")

    # Plotly Chart
    fig = go.Figure()
    
    # Primary Area Price
    fig.add_trace(go.Scatter(
        x=stock_hist['date'], 
        y=stock_hist['close_price'],
        mode='lines',
        name='Close Price',
        line=dict(color='#00E676', width=2),
        fill='tonexty',
        fillcolor='rgba(0, 230, 118, 0.05)'
    ))
    
    # Moving Averages
    if show_ma:
        fig.add_trace(go.Scatter(
            x=stock_hist['date'], y=stock_hist['SMA_20'],
            mode='lines', name='20-Day SMA',
            line=dict(color='#FFD600', width=1.5, dash='dash')
        ))
        fig.add_trace(go.Scatter(
            x=stock_hist['date'], y=stock_hist['SMA_50'],
            mode='lines', name='50-Day SMA',
            line=dict(color='#FF1744', width=1.5, dash='dot')
        ))

    fig.update_layout(
        title=f"{stock_info['name']} ({selected_ticker}) Daily Trajectory",
        template="plotly_dark",
        height=450,
        hovermode="x unified",
        xaxis=dict(showgrid=False),
        yaxis=dict(title="Price (₹)", showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
        margin=dict(l=10, r=10, t=40, b=10)
    )
    st.plotly_chart(fig, use_container_width=True)

# --- TAB 2: SECTOR ANALYTICS ---
with tab2:
    st.subheader("Sector Breakdown & Capital Distribution")
    
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        sector_mcap = stocks_df.groupby('sector')['market_cap'].sum().reset_index()
        fig_pie = px.pie(
            sector_mcap, 
            values='market_cap', 
            names='sector',
            title="Market Cap Concentration by Sector",
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.Darkmint
        )
        fig_pie.update_layout(template="plotly_dark", height=400)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_s2:
        sector_pe = stocks_df[stocks_df['pe_ratio'] > 0].groupby('sector')['pe_ratio'].mean().reset_index()
        fig_sec_pe = px.bar(
            sector_pe, 
            x='sector', 
            y='pe_ratio',
            title="Average P/E Ratio per Sector",
            color='pe_ratio',
            color_continuous_scale='Mint',
            labels={'pe_ratio': 'Avg P/E', 'sector': 'Sector'}
        )
        fig_sec_pe.update_layout(template="plotly_dark", height=400)
        st.plotly_chart(fig_sec_pe, use_container_width=True)

# --- TAB 3: VALUATION HEATMAP ---
with tab3:
    st.subheader("Institutional Sector & Valuation Treemap")
    st.markdown("Block size represents **Market Cap**. Color represents **P/E Ratio** (Green = Cheaper, Red = Expensive).")

    valid_pe_df = stocks_df[stocks_df['pe_ratio'] > 0].copy()
    
    # Custom Dark Mode Color Scale (Green -> Dark Slate -> Red)
    dark_diverging_scale = [
        [0.0, '#00E676'],  # Neon Green (Low P/E)
        [0.5, '#1A1F2C'],  # Dark Slate (Median P/E)
        [1.0, '#FF1744']   # Bright Red (High P/E)
    ]
    
    # Generate the Treemap
    fig_tree = px.treemap(
        valid_pe_df,
        path=[px.Constant("Market Overview"), 'sector', 'ticker'],
        values='market_cap',
        color='pe_ratio',
        custom_data=['name', 'price', 'pe_ratio', 'market_cap'],
        color_continuous_scale=dark_diverging_scale,
        color_continuous_midpoint=valid_pe_df['pe_ratio'].median()
    )
    
    # Polish the UI: Padding, dark borders, and crisp off-white text
    fig_tree.update_traces(
        textinfo="label+value",
        texttemplate="<b>%{label}</b><br>₹%{value:,.0f} Cr",
        hovertemplate="<b>%{customdata[0]}</b><br>Sector: %{parent}<br>Price: ₹%{customdata[1]:,.2f}<br>P/E Ratio: %{customdata[2]:.2f}x<br>Market Cap: ₹%{customdata[3]:,.0f} Cr<extra></extra>",
        marker=dict(line=dict(color='#0E1117', width=2)),
        tiling=dict(pad=15),
        textfont=dict(size=14, color="#E0E6ED"), # Crisp off-white for perfect contrast
        root_color="#0E1117"
    )
    
    fig_tree.update_layout(
        template="plotly_dark", 
        height=650, 
        margin=dict(t=30, l=10, r=10, b=10),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    st.plotly_chart(fig_tree, use_container_width=True)

# --- TAB 4: ADVANCED SCREENER ---
with tab4:
    st.subheader("Interactive Stock Screener")
    
    f1, f2, f3 = st.columns(3)
    with f1:
        selected_sec = st.multiselect("Filter by Sector", list(set(SECTORS.values())), default=list(set(SECTORS.values())))
    with f2:
        min_mcap = st.slider("Min Market Cap (Cr)", 0, int(total_mcap/2), 0, step=5000)
    with f3:
        max_pe = st.slider("Max P/E Ratio", 0.0, 100.0, 70.0, step=5.0)

    filtered = stocks_df[
        (stocks_df['sector'].isin(selected_sec)) &
        (stocks_df['market_cap'] >= min_mcap) &
        (stocks_df['pe_ratio'] <= max_pe)
    ]

    st.markdown(f"Showing **{len(filtered)}** matched stocks:")
    st.dataframe(
        filtered[['ticker', 'name', 'sector', 'price', 'market_cap', 'pe_ratio']],
        column_config={
            "ticker": st.column_config.TextColumn("Ticker", width="small"),
            "name": st.column_config.TextColumn("Company Name", width="medium"),
            "sector": st.column_config.TextColumn("Sector"),
            "price": st.column_config.NumberColumn("Price", format="₹%.2f"),
            "market_cap": st.column_config.ProgressColumn(
                "Market Cap (₹ Cr)",
                format="%d",
                min_value=0,
                max_value=int(stocks_df['market_cap'].max()) # Scales bar relative to Reliance
            ),
            "pe_ratio": st.column_config.NumberColumn("P/E Ratio", format="%.2fx")
        },
        hide_index=True,
        use_container_width=True
    )

conn.close()
