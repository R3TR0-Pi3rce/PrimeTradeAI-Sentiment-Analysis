import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Ensure directory for plots exists
os.makedirs("plots", exist_ok=True)

# 1. Load data
print("Loading datasets...")
fg_df = pd.read_csv("fear_greed_index.csv")
fg_df['date'] = pd.to_datetime(fg_df['date'])

trader_df = pd.read_csv("historical_data.csv")
trader_df['datetime'] = pd.to_datetime(trader_df['Timestamp'], unit='ms')
trader_df['date'] = pd.to_datetime(trader_df['datetime'].dt.date)

# 2. Merge datasets
print("Merging data...")
merged_df = pd.merge(trader_df, fg_df, on='date', how='inner')

# 3. Create helper classification for sentiment index value
# Usually: 0-25 Extreme Fear, 26-45 Fear, 46-55 Neutral, 56-75 Greed, 76-100 Extreme Greed
# Let's inspect the sentiment index 'value' distribution in our merged data:
print("Fear & Greed Index values summary:")
print(merged_df['value'].describe())
print(merged_df['classification'].value_counts())

# 4. Trader Profile & Cohort Analysis
print("\nPerforming Trader-level aggregations...")
trader_metrics = []

for account, group in merged_df.groupby('Account'):
    total_pnl = group['Closed PnL'].sum()
    total_volume = group['Size USD'].sum()
    num_trades = len(group)
    
    # Win rate: defined on trades with non-zero PnL
    non_zero_pnl = group[group['Closed PnL'] != 0]
    wins = non_zero_pnl[non_zero_pnl['Closed PnL'] > 0]
    win_rate = len(wins) / len(non_zero_pnl) if len(non_zero_pnl) > 0 else 0.0
    
    # Taker ratio (Crossed = True means taker)
    taker_ratio = group['Crossed'].mean()
    
    # Avg Trade Size
    avg_size = group['Size USD'].mean()
    
    # Fees
    total_fees = group['Fee'].sum()
    
    # Long vs Short
    longs = group[group['Direction'].isin(['Open Long', 'Close Long'])]
    shorts = group[group['Direction'].isin(['Open Short', 'Close Short'])]
    total_dir_trades = len(longs) + len(shorts)
    long_ratio = len(longs) / total_dir_trades if total_dir_trades > 0 else 0.5
    
    trader_metrics.append({
        'Account': account,
        'Total PnL': total_pnl,
        'Total Volume': total_volume,
        'Num Trades': num_trades,
        'Win Rate': win_rate,
        'Taker Ratio': taker_ratio,
        'Avg Size': avg_size,
        'Total Fees': total_fees,
        'Long Ratio': long_ratio
    })

trader_metrics_df = pd.DataFrame(trader_metrics)
print(f"Aggregated {len(trader_metrics_df)} traders.")

# 5. Cohort Clustering using K-Means
print("Clustering traders into cohorts...")
features = ['Total PnL', 'Total Volume', 'Num Trades', 'Win Rate', 'Taker Ratio']
scaler = StandardScaler()
scaled_features = scaler.fit_transform(trader_metrics_df[features])

# Let's use 3 clusters
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
trader_metrics_df['Cluster'] = kmeans.fit_predict(scaled_features)

# Define human-friendly cohort names based on cluster centroids
centroids = trader_metrics_df.groupby('Cluster')[features].mean()
print("\nCluster Centroids:")
print(centroids)

# Let's label the cohorts dynamically based on characteristics:
# Profile 1: High PnL & High Win Rate -> "Alpha Whales"
# Profile 2: High Trades & Lower PnL -> "High-Frequency Scalpers"
# Profile 3: Lower Win Rate or highly negative PnL -> "Retail Gamblers"
# Or we can sort clusters by PnL and label them:
sorted_clusters_by_pnl = centroids['Total PnL'].sort_values(ascending=False).index.tolist()
cohort_mapping = {
    sorted_clusters_by_pnl[0]: "Alpha Whales",
    sorted_clusters_by_pnl[1]: "Moderate Scalpers",
    sorted_clusters_by_pnl[2]: "Retail Gamblers"
}
trader_metrics_df['Cohort'] = trader_metrics_df['Cluster'].map(cohort_mapping)
print("\nTrader Cohort Counts:")
print(trader_metrics_df['Cohort'].value_counts())

# Save trader metrics with cohorts
trader_metrics_df.to_csv("trader_cohorts.csv", index=False)

# Add Cohort information back to the merged transaction dataframe
merged_df = pd.merge(merged_df, trader_metrics_df[['Account', 'Cohort']], on='Account', how='left')

# 6. Sentiment vs. Trader Performance Analysis
print("\nAnalyzing sentiment relationships...")

# Sentiment vs. Volume, PnL, Win Rate, Taker Ratio
sentiment_summary = merged_df.groupby(['classification']).agg(
    Avg_Closed_PnL=('Closed PnL', 'mean'),
    Total_Closed_PnL=('Closed PnL', 'sum'),
    Avg_Trade_Size=('Size USD', 'mean'),
    Total_Volume=('Size USD', 'sum'),
    Taker_Ratio=('Crossed', 'mean'),
    Trade_Count=('Trade ID', 'count')
).reset_index()

print("\nSentiment Aggregates:")
print(sentiment_summary)
sentiment_summary.to_csv("sentiment_aggregates.csv", index=False)

# Cohort-specific response to Sentiment
cohort_sentiment = merged_df.groupby(['Cohort', 'classification']).agg(
    Avg_Closed_PnL=('Closed PnL', 'mean'),
    Total_Closed_PnL=('Closed PnL', 'sum'),
    Total_Volume=('Size USD', 'sum'),
    Taker_Ratio=('Crossed', 'mean'),
    Trade_Count=('Trade ID', 'count')
).reset_index()

# Calculate Win Rate per cohort per sentiment
win_rates_cohort_sentiment = []
for (cohort, sentiment), gp in merged_df.groupby(['Cohort', 'classification']):
    nz = gp[gp['Closed PnL'] != 0]
    w = nz[nz['Closed PnL'] > 0]
    wr = len(w) / len(nz) if len(nz) > 0 else 0.0
    
    # Long opening ratio
    long_ops = len(gp[gp['Direction'] == 'Open Long'])
    short_ops = len(gp[gp['Direction'] == 'Open Short'])
    tot_ops = long_ops + short_ops
    long_op_ratio = long_ops / tot_ops if tot_ops > 0 else 0.5
    
    win_rates_cohort_sentiment.append({
        'Cohort': cohort,
        'Sentiment': sentiment,
        'Win Rate': wr,
        'Long Opening Ratio': long_op_ratio
    })
win_rates_cs_df = pd.DataFrame(win_rates_cohort_sentiment)
cohort_sentiment = pd.merge(cohort_sentiment, win_rates_cs_df, left_on=['Cohort', 'classification'], right_on=['Cohort', 'Sentiment']).drop(columns=['Sentiment'])

print("\nCohort Response to Sentiment:")
print(cohort_sentiment)
cohort_sentiment.to_csv("cohort_sentiment_analysis.csv", index=False)

# 7. Generate Visualizations

# Set style
sns.set_theme(style="darkgrid")
plt.rcParams['figure.facecolor'] = '#121212'
plt.rcParams['axes.facecolor'] = '#1e1e1e'
plt.rcParams['axes.labelcolor'] = 'white'
plt.rcParams['xtick.color'] = 'white'
plt.rcParams['ytick.color'] = 'white'
plt.rcParams['text.color'] = 'white'
plt.rcParams['grid.color'] = '#333333'

# Plot 1: Cohort Scatter (Volume vs. PnL)
fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(
    data=trader_metrics_df, 
    x='Total Volume', 
    y='Total PnL', 
    hue='Cohort', 
    palette='viridis', 
    size='Num Trades', 
    sizes=(40, 400),
    ax=ax
)
ax.set_title("Trader Segmentation: Total Volume vs. Realized PnL", fontsize=14, color='white')
ax.set_xlabel("Total Trading Volume (USD)", fontsize=12)
ax.set_ylabel("Total Realized PnL (USD)", fontsize=12)
plt.savefig("plots/trader_cohorts_scatter.png", dpi=150, bbox_inches='tight')
plt.close()

# Plot 2: Average Closed PnL by Sentiment for each Cohort
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(
    data=cohort_sentiment,
    x='classification',
    y='Avg_Closed_PnL',
    hue='Cohort',
    palette='magma',
    ax=ax
)
ax.set_title("Average Closed PnL by Market Sentiment", fontsize=14, color='white')
ax.set_xlabel("Market Sentiment Classification", fontsize=12)
ax.set_ylabel("Average Realized PnL (USD)", fontsize=12)
plt.savefig("plots/avg_pnl_by_sentiment.png", dpi=150, bbox_inches='tight')
plt.close()

# Plot 3: Win Rate by Sentiment for each Cohort
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(
    data=cohort_sentiment,
    x='classification',
    y='Win Rate',
    hue='Cohort',
    palette='viridis',
    ax=ax
)
ax.set_title("Win Rate by Market Sentiment", fontsize=14, color='white')
ax.set_xlabel("Market Sentiment Classification", fontsize=12)
ax.set_ylabel("Win Rate (%)", fontsize=12)
plt.savefig("plots/win_rate_by_sentiment.png", dpi=150, bbox_inches='tight')
plt.close()

# Plot 4: Long Opening Ratio vs. Sentiment
fig, ax = plt.subplots(figsize=(10, 6))
sns.lineplot(
    data=cohort_sentiment,
    x='classification',
    y='Long Opening Ratio',
    hue='Cohort',
    marker='o',
    linewidth=2.5,
    palette='coolwarm',
    ax=ax
)
ax.set_title("Long Position Openings Ratio by Market Sentiment", fontsize=14, color='white')
ax.set_xlabel("Market Sentiment Classification", fontsize=12)
ax.set_ylabel("Long Opening Ratio (Longs / Total Opens)", fontsize=12)
plt.savefig("plots/long_ratio_by_sentiment.png", dpi=150, bbox_inches='tight')
plt.close()

# 8. Save structured summary for Streamlit dashboard config
summary_data = {
    "total_trades": int(len(merged_df)),
    "unique_accounts": int(merged_df['Account'].nunique()),
    "total_volume_usd": float(merged_df['Size USD'].sum()),
    "total_realized_pnl": float(merged_df['Closed PnL'].sum()),
    "overall_win_rate": float(len(merged_df[merged_df['Closed PnL'] > 0]) / len(merged_df[merged_df['Closed PnL'] != 0])),
    "overall_taker_ratio": float(merged_df['Crossed'].mean())
}
with open("summary_metrics.json", "w") as f:
    json.dump(summary_data, f, indent=4)

print("\nAnalysis script finished successfully! Summary CSVs and plots are generated.")
