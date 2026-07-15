import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create directories
os.makedirs("plots", exist_ok=True)

print("Loading fear_greed_index.csv...")
fg_df = pd.read_csv("fear_greed_index.csv")
# Convert date to datetime
fg_df['date'] = pd.to_datetime(fg_df['date'])
print(f"Fear & Greed Index Date Range: {fg_df['date'].min()} to {fg_df['date'].max()}")
print(f"Fear & Greed Index Classes: {fg_df['classification'].value_counts().to_dict()}")

print("\nLoading historical_data.csv...")
# Since it is large, let's load it and convert timestamps
trader_df = pd.read_csv("historical_data.csv")

# Let's inspect the timestamps
print("Timestamp samples:")
print(trader_df[['Timestamp IST', 'Timestamp']].head())

# The 'Timestamp' seems to be Unix epoch ms. Let's convert it to datetime.
# Let's inspect if it's in milliseconds. E.g., 1.73e12 ms = 1730000000000 ms.
# 1730000000000 / 1000 = 1730000000 seconds. 
# Unix time 1730000000 is Sunday, October 27, 2024. That is correct!
trader_df['datetime'] = pd.to_datetime(trader_df['Timestamp'], unit='ms')
trader_df['date'] = trader_df['datetime'].dt.date
trader_df['date'] = pd.to_datetime(trader_df['date'])

print(f"Trader Data Date Range: {trader_df['date'].min()} to {trader_df['date'].max()}")
print(f"Number of unique accounts: {trader_df['Account'].nunique()}")
print(f"Number of unique coins: {trader_df['Coin'].nunique()}")
print(f"Coin value counts (top 10):")
print(trader_df['Coin'].value_counts().head(10))

# Clean closed PnL
# Wait, let's check Closed PnL data type
print("\nClosed PnL data type:", trader_df['Closed PnL'].dtype)
print("Closed PnL missing values:", trader_df['Closed PnL'].isnull().sum())

# Merge the datasets on 'date'
print("\nMerging datasets on 'date'...")
merged_df = pd.merge(trader_df, fg_df, on='date', how='inner')
print(f"Merged Data rows: {len(merged_df)}")
print(f"Merged Date Range: {merged_df['date'].min()} to {merged_df['date'].max()}")

# Basic distributions
print("\nSummary Statistics of Merged Data:")
print(merged_df[['Size USD', 'Closed PnL', 'value']].describe())

# Save basic stats
with open("eda_summary.txt", "w") as f:
    f.write("=== EDA SUMMARY ===\n")
    f.write(f"Fear & Greed Index Range: {fg_df['date'].min()} to {fg_df['date'].max()}\n")
    f.write(f"Trader Data Range: {trader_df['date'].min()} to {trader_df['date'].max()}\n")
    f.write(f"Overlap Range: {merged_df['date'].min()} to {merged_df['date'].max()}\n")
    f.write(f"Unique Accounts: {trader_df['Account'].nunique()}\n")
    f.write(f"Unique Coins: {trader_df['Coin'].nunique()}\n")
    f.write(f"Total Merged Trades: {len(merged_df)}\n")

print("\nEDA script complete. Summary saved to eda_summary.txt.")
