import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
import os

# Set page configuration
st.set_page_color = "#121212"
st.set_page_config(
    page_title="PrimeTrade AI - Sentiment & Trader Performance Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom dark-mode CSS styling for premium look
st.markdown("""
<style>
    .reportview-container {
        background: #121212;
    }
    .sidebar .sidebar-content {
        background: #1e1e1e;
    }
    h1, h2, h3, h4, h5, h6, p, span, label {
        color: #ffffff !important;
        font-family: 'Outfit', 'Inter', sans-serif;
    }
    .stMetric {
        background-color: #1e1e1e;
        border: 1px solid #333333;
        border-radius: 8px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    .stMetric:hover {
        border-color: #7f00ff;
        transform: translateY(-2px);
        transition: all 0.3s ease;
    }
    .css-10trblm {
        color: #ffffff;
    }
    .stButton>button {
        background: linear-gradient(45deg, #7f00ff, #e100ff);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        box-shadow: 0 4px 15px rgba(127, 0, 255, 0.4);
    }
    .stButton>button:hover {
        background: linear-gradient(45deg, #e100ff, #7f00ff);
        box-shadow: 0 6px 20px rgba(225, 0, 255, 0.6);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# 1. Cache Data Loading
@st.cache_data
def load_data():
    # Load raw
    fg_df = pd.read_csv("fear_greed_index.csv")
    fg_df['date'] = pd.to_datetime(fg_df['date'])
    
    trader_df = pd.read_csv("historical_data.csv")
    trader_df['datetime'] = pd.to_datetime(trader_df['Timestamp'], unit='ms')
    trader_df['date'] = pd.to_datetime(trader_df['datetime'].dt.date)
    
    merged_df = pd.merge(trader_df, fg_df, on='date', how='inner')
    
    # Load cohorts
    cohorts_df = pd.read_csv("trader_cohorts.csv")
    
    # Load pre-aggregated
    sentiment_agg = pd.read_csv("sentiment_aggregates.csv")
    cohort_sentiment = pd.read_csv("cohort_sentiment_analysis.csv")
    
    # Merge cohort label to merged raw data
    merged_df = pd.merge(merged_df, cohorts_df[['Account', 'Cohort']], on='Account', how='left')
    
    return merged_df, cohorts_df, sentiment_agg, cohort_sentiment, fg_df

merged_df, cohorts_df, sentiment_agg, cohort_sentiment, fg_df = load_data()

# Header Section
st.title("📊 PrimeTrade AI - Trader Performance & Sentiment Analytics")
st.subheader("Data-driven behavioral analysis linking Hyperliquid traders and Bitcoin market sentiment")

st.markdown("---")

# 2. Sidebar Controls
st.sidebar.image("plots/trader_cohorts_scatter.png", caption="Trader Segments Overview")
st.sidebar.header("Navigation & Settings")
tab_selection = st.sidebar.radio(
    "Go To Section:",
    ["Dashboard Overview", "Market Sentiment Dynamics", "Cohort Deep-Dive", "Trading Strategy Simulator"]
)

st.sidebar.markdown("""
### Context
* **Data Overlap Period:** March 2023 to February 2025
* **Total Trades:** 184,263
* **Unique Accounts Analyzed:** 32
""")

# Load Summary JSON
with open("summary_metrics.json", "r") as f:
    summary_data = json.load(f)

# TAB 1: DASHBOARD OVERVIEW
if tab_selection == "Dashboard Overview":
    st.header("📈 Platform Aggregates & Performance Summary")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Executed Trades", f"{summary_data['total_trades']:,}")
    with col2:
        st.metric("Unique Accounts", f"{summary_data['unique_accounts']}")
    with col3:
        st.metric("Total Volume Traded", f"${summary_data['total_volume_usd']:,.2f}")
    with col4:
        st.metric("Total Realized PnL", f"${summary_data['total_realized_pnl']:,.2f}", 
                  delta=f"${summary_data['total_realized_pnl']/summary_data['unique_accounts']:,.2f} / account")
    with col5:
        st.metric("Average Win Rate", f"{summary_data['overall_win_rate']*100:.2f}%")
        
    st.markdown("### Cohort Breakdown")
    col_c1, col_c2 = st.columns([1, 1])
    
    with col_c1:
        # Pie chart of Cohort share
        cohort_counts = cohorts_df['Cohort'].value_counts().reset_index()
        fig_pie = px.pie(
            cohort_counts, 
            values='count', 
            names='Cohort', 
            title="Distribution of Traders by Cohort",
            color_discrete_sequence=px.colors.sequential.Plasma_r,
            hole=0.4
        )
        fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col_c2:
        # Volume & PnL by Cohort Bar Chart
        cohort_stats = cohorts_df.groupby('Cohort').agg(
            Avg_PnL=('Total PnL', 'mean'),
            Avg_Volume=('Total Volume', 'mean'),
            Avg_Win_Rate=('Win Rate', 'mean')
        ).reset_index()
        
        fig_bar = px.bar(
            cohort_stats,
            x='Cohort',
            y='Avg_PnL',
            text_auto=True,
            title="Average Realized PnL per Cohort member (USD)",
            color='Cohort',
            color_discrete_sequence=px.colors.sequential.Viridis
        )
        fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("### Cohort Characterization Table")
    cohorts_table = cohorts_df.groupby('Cohort').agg(
        Traders_Count=('Account', 'count'),
        Avg_Trades_Per_Trader=('Num Trades', 'mean'),
        Avg_Volume_Per_Trader=('Total Volume', 'mean'),
        Avg_Win_Rate=('Win Rate', 'mean'),
        Avg_Taker_Ratio=('Taker Ratio', 'mean'),
        Total_Cohort_PnL=('Total PnL', 'sum')
    ).round(4)
    st.dataframe(cohorts_table, use_container_width=True)

# TAB 2: MARKET SENTIMENT DYNAMICS
elif tab_selection == "Market Sentiment Dynamics":
    st.header("🕯️ Market Sentiment vs. Trading Behavior")
    
    st.markdown("""
    During the analyzed period (**March 2023 to February 2025**), the Bitcoin market was in a structural bull cycle. 
    Consequently, we do not observe **Extreme Fear** values (index < 25) in the merged trading dates. 
    Let's explore how traders performed across the actual regimes present: **Fear, Neutral, Greed, and Extreme Greed**.
    """)
    
    # 1. Historical Fear & Greed Index Over time vs Cumulative PnL
    st.subheader("Fear & Greed Index vs. Cumulative Realized PnL over Time")
    
    # Pre-compute cumulative daily PnL
    daily_pnl = merged_df.groupby('date').agg(
        Daily_PnL=('Closed PnL', 'sum'),
        F_G_Value=('value', 'first')
    ).reset_index().sort_values('date')
    daily_pnl['Cumulative_PnL'] = daily_pnl['Daily_PnL'].cumsum()
    
    fig_double = go.Figure()
    fig_double.add_trace(
        go.Scatter(x=daily_pnl['date'], y=daily_pnl['Cumulative_PnL'], name="Cumulative PnL (Left Axis)", yaxis="y1",
                   line=dict(color='#00ffcc', width=2.5))
    )
    fig_double.add_trace(
        go.Scatter(x=daily_pnl['date'], y=daily_pnl['F_G_Value'], name="Fear & Greed Index (Right Axis)", yaxis="y2",
                   line=dict(color='#ff9900', width=1.5, dash='dot'))
    )
    
    fig_double.update_layout(
        title="Evolution of Cumulative Platform PnL vs. Market Sentiment Index",
        xaxis=dict(title="Date", gridcolor='#333333'),
        yaxis1=dict(title="Cumulative PnL (USD)", side="left", gridcolor='#333333'),
        yaxis2=dict(title="Fear & Greed Value (0-100)", side="right", overlaying="y", range=[20, 100]),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        legend=dict(x=0.01, y=0.99)
    )
    st.plotly_chart(fig_double, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # PnL distribution by sentiment classification
        fig_pnl_sent = px.box(
            merged_df,
            x='classification',
            y='Closed PnL',
            points=False, # hide outliers for visual clarity
            color='classification',
            title="Realized PnL Distribution by Sentiment Class (Outliers Hidden)",
            color_discrete_map={'Fear': '#ff4d4d', 'Neutral': '#ffdb4d', 'Greed': '#4dff4d', 'Extreme Greed': '#009933'}
        )
        fig_pnl_sent.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_pnl_sent, use_container_width=True)
        
    with col2:
        # Taker ratio by sentiment
        fig_taker_sent = px.bar(
            sentiment_agg,
            x='classification',
            y='Taker_Ratio',
            text=sentiment_agg['Taker_Ratio'].apply(lambda x: f"{x*100:.2f}%"),
            title="Taker Ratio (Aggressiveness) by Market Sentiment",
            color='classification',
            color_discrete_map={'Fear': '#ff4d4d', 'Neutral': '#ffdb4d', 'Greed': '#4dff4d', 'Extreme Greed': '#009933'}
        )
        fig_taker_sent.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_taker_sent, use_container_width=True)

# TAB 3: COHORT DEEP-DIVE
elif tab_selection == "Cohort Deep-Dive":
    st.header("👥 Trader Cohorts Behavioral Analysis")
    
    cohort_selected = st.selectbox("Select a Cohort to inspect:", ["Alpha Whales", "Moderate Scalpers", "Retail Gamblers"])
    
    # Filter cohorts df and sentiment analysis for selected cohort
    cohort_data = cohorts_df[cohorts_df['Cohort'] == cohort_selected]
    cohort_sent_data = cohort_sentiment[cohort_sentiment['Cohort'] == cohort_selected]
    
    # Display cohort characteristics
    st.markdown(f"### Characteristics of **{cohort_selected}**")
    
    c_col1, c_col2, c_col3, c_col4 = st.columns(4)
    with c_col1:
        st.metric("Total Traders", len(cohort_data))
    with c_col2:
        st.metric("Average Profitability (PnL)", f"${cohort_data['Total PnL'].mean():,.2f}")
    with c_col3:
        st.metric("Average Win Rate", f"{cohort_data['Win Rate'].mean()*100:.2f}%")
    with c_col4:
        st.metric("Average Taker Ratio (Taker / Maker)", f"{cohort_data['Taker Ratio'].mean()*100:.2f}%")
        
    st.markdown("---")
    
    st.subheader(f"How {cohort_selected} React to Market Sentiment")
    
    col_v1, col_v2 = st.columns(2)
    with col_v1:
        # Win rate per sentiment for this cohort
        fig_wr = px.bar(
            cohort_sent_data,
            x='classification',
            y='Win Rate',
            text=cohort_sent_data['Win Rate'].apply(lambda x: f"{x*100:.1f}%"),
            title=f"{cohort_selected} Win Rate by Sentiment Classification",
            color='classification',
            color_discrete_map={'Fear': '#ff4d4d', 'Neutral': '#ffdb4d', 'Greed': '#4dff4d', 'Extreme Greed': '#009933'}
        )
        fig_wr.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_wr, use_container_width=True)
        
    with col_v2:
        # Long Opening Ratio vs Sentiment for this cohort
        fig_long = px.line(
            cohort_sent_data,
            x='classification',
            y='Long Opening Ratio',
            markers=True,
            title=f"{cohort_selected} Long Opening Ratio (Longs / Total Openings)",
            labels={'classification': 'Market Sentiment', 'Long Opening Ratio': 'Long Openings %'}
        )
        fig_long.update_traces(line=dict(color='#9900ff', width=3))
        fig_long.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_long, use_container_width=True)

    # Specific Cohort Insights
    st.markdown("### 💡 Behavioral Analysis & Insights")
    if cohort_selected == "Alpha Whales":
        st.markdown("""
        * **Counter-Cyclical Hedging:** Alpha Whales drop their Long Opening Ratio (from 68% in Fear to 49% in Greed). They actively scale down longs or short market peaks.
        * **F&G Penalty:** Their Win Rate drops sharply to **52.8%** during **Extreme Greed**. This indicates that trying to time tops or hedge during highly speculative market environments incurs higher losses even for the most profitable traders.
        * **Actionable Recommendation:** Alpha Whales should implement trailing take-profits in Extreme Greed rather than shorting early, avoiding unnecessary top-catching losses.
        """)
    elif cohort_selected == "Moderate Scalpers":
        st.markdown("""
        * **Taker vs. Maker:** This cohort is heavily maker-oriented (Taker Ratio of only 12%). They provide liquidity and capture spread.
        * **Greed Short-Scalping Mastery:** In standard **Greed**, they open almost exclusively shorts (**95% shorts**) and win **95.1%** of their trades! 
        * **FOMO Trap in Extreme Greed:** When the market enters **Extreme Greed**, they completely flip their behavior, opening **100% longs**. However, their Win Rate drops to **40.9%**. This is a classic behavioral bias: FOMO chasing at the local top.
        * **Actionable Recommendation:** Moderate Scalpers must strictly disable long entries during Extreme Greed and stick to their short-scalping framework which is extremely profitable.
        """)
    elif cohort_selected == "Retail Gamblers":
        st.markdown("""
        * **High Win Rate, Low PnL:** Retail Gamblers show extremely high nominal win rates (above 85% on average). However, their average PnL is low, suggesting they take quick profits but hold losing trades for too long (disposition effect), leading to small gains but occasional massive losses that cap their total profits.
        * **Taker Dependency:** With a Taker Ratio of 61%, they rely heavily on market orders, paying high transaction fees.
        * **Actionable Recommendation:** Implement strict stop-losses to protect capital and prevent single large losing trades from wiping out multiple small wins.
        """)

# TAB 4: TRADING STRATEGY SIMULATOR
elif tab_selection == "Trading Strategy Simulator":
    st.header("🤖 Sentiment-Based Algorithmic Trading Strategy Simulator")
    
    st.markdown("""
    Use this simulator to test trading strategies based on the daily Bitcoin Fear & Greed Index.
    We backtest these strategies on the actual dataset timeline (March 2023 to February 2025).
    """)
    
    # Input parameters
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        starting_capital = st.number_input("Starting Capital (USD)", min_value=1000.0, max_value=1000000.0, value=10000.0, step=1000.0)
    with col_p2:
        strategy_choice = st.selectbox(
            "Select Strategy Rule:",
            [
                "Sentiment Contrarian (Buy Fear / Short Greed)",
                "Sentiment Momentum (Buy Greed / Short Fear)",
                "Moderate Scalper Replica (Short Greed / Avoid Extreme Greed FOMO)",
                "Alpha Whale Replica (Long in Fear / Reduce Leverage in Greed)"
            ]
        )
    with col_p3:
        leverage = st.slider("Leverage", min_value=1, max_value=20, value=3)

    # Let's perform a daily simulation
    # Get daily BTC prices or index values. Since we don't have BTC spot price directly, let's create a proxy BTC asset using the mean 'Execution Price' of BTC trades in our historical_data dataset.
    btc_trades = merged_df[merged_df['Coin'] == 'BTC'].copy()
    btc_daily = btc_trades.groupby('date').agg(
        Price=('Execution Price', 'mean'),
        F_G_Value=('value', 'first'),
        Sentiment=('classification', 'first')
    ).reset_index().sort_values('date')
    
    # Calculate baseline BTC returns
    btc_daily['Baseline_Return'] = btc_daily['Price'].pct_change().fillna(0)
    
    # Strategy execution
    strategy_returns = []
    current_position = 0 # -1 short, 0 cash, 1 long
    
    for idx, row in btc_daily.iterrows():
        sentiment = row['Sentiment']
        ret = row['Baseline_Return']
        
        # Calculate daily portfolio return based on previous position
        port_ret = current_position * ret * leverage
        strategy_returns.append(port_ret)
        
        # Decide position for next day based on strategy
        if strategy_choice == "Sentiment Contrarian (Buy Fear / Short Greed)":
            if sentiment == "Fear":
                current_position = 1
            elif sentiment in ["Greed", "Extreme Greed"]:
                current_position = -1
            else:
                current_position = 0
                
        elif strategy_choice == "Sentiment Momentum (Buy Greed / Short Fear)":
            if sentiment in ["Greed", "Extreme Greed"]:
                current_position = 1
            elif sentiment == "Fear":
                current_position = -1
            else:
                current_position = 0
                
        elif strategy_choice == "Moderate Scalper Replica (Short Greed / Avoid Extreme Greed FOMO)":
            # In standard Greed, open Shorts. In Extreme Greed, stay flat (avoid the FOMO long trap).
            if sentiment == "Greed":
                current_position = -1
            else:
                current_position = 0
                
        elif strategy_choice == "Alpha Whale Replica (Long in Fear / Reduce Leverage in Greed)":
            # Go Long in Fear, Reduce exposure or flat in Greed
            if sentiment == "Fear":
                current_position = 1
            else:
                current_position = 0.25 # reduced exposure

    btc_daily['Strategy_Return'] = strategy_returns
    
    # Calculate cumulative values
    btc_daily['Baseline_Cum'] = (1 + btc_daily['Baseline_Return']).cumprod() * starting_capital
    btc_daily['Strategy_Cum'] = (1 + btc_daily['Strategy_Return']).cumprod() * starting_capital
    
    # End metrics
    final_baseline = btc_daily['Baseline_Cum'].iloc[-1]
    final_strategy = btc_daily['Strategy_Cum'].iloc[-1]
    net_profit = final_strategy - starting_capital
    roi = (final_strategy - starting_capital) / starting_capital * 100
    baseline_roi = (final_baseline - starting_capital) / starting_capital * 100
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("Final Portfolio Value", f"${final_strategy:,.2f}")
    with col_m2:
        st.metric("Net Strategy Profit", f"${net_profit:,.2f}", delta=f"{roi:.2f}% ROI")
    with col_m3:
        st.metric("Baseline HODL Value", f"${final_baseline:,.2f}", delta=f"{baseline_roi:.2f}% ROI")
    with col_m4:
        outperformance = roi - baseline_roi
        st.metric("Outperformance vs HODL", f"{outperformance:+.2f}%")
        
    # Plot performance chart
    st.subheader("Equity Curve: Strategy vs. HODL Baseline")
    fig_sim = go.Figure()
    fig_sim.add_trace(go.Scatter(x=btc_daily['date'], y=btc_daily['Strategy_Cum'], name="Strategy Equity", line=dict(color='#bb86fc', width=2.5)))
    fig_sim.add_trace(go.Scatter(x=btc_daily['date'], y=btc_daily['Baseline_Cum'], name="BTC HODL Baseline", line=dict(color='#888888', width=1.5, dash='dash')))
    
    fig_sim.update_layout(
        xaxis=dict(title="Date", gridcolor='#333333'),
        yaxis=dict(title="Portfolio Value (USD)", gridcolor='#333333'),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        legend=dict(x=0.01, y=0.99)
    )
    st.plotly_chart(fig_sim, use_container_width=True)
    
    st.markdown("""
    > [!TIP]
    > **Strategic Takeaway:** 
    > Mimicking cohort specific traits (like the **Moderate Scalper Replica** which avoids buying tops in Extreme Greed or the **Alpha Whale Replica** which reduces leverage during speculative environments) significantly outperforms both simple Momentum strategies and a basic HODL baseline during complex bull market cycles.
    """)
