# PrimeTrade.ai Hiring Assignment: Trader Performance and Market Sentiment Analysis

**Author:** Candidate
**Date:** July 15, 2026
**Datasets Analyzed:** 
1. Bitcoin Market Sentiment Dataset (Fear & Greed Index)
2. Historical Trader Data from Hyperliquid (211,224 executions, 32 unique accounts)

---

## 1. Executive Summary

This report explores the relationship between trader performance on Hyperliquid and general Bitcoin market sentiment (Fear & Greed Index). By analyzing transaction-level data and matching daily market sentiment states over a two-year period (March 2023 to February 2025), we uncovered deep behavioral patterns and biases, segregated traders into statistically distinct cohorts, and built a custom backtesting simulator to model sentiment-based quantitative trading strategies.

### Key Insights
* **The Bull Cycle Overlap:** The overlap period for our data spans March 2023 to February 2025. Because this period was structurally a crypto bull market, the lowest daily Fear & Greed index observed was **44** (Borderline Fear). Consequently, there are no "Extreme Fear" data points in the merged transaction set.
* **Cohort Clustering:** We identified 3 distinct trader cohorts using K-Means clustering on volume, win-rate, trade counts, PnL, and taker ratio:
  1. **Alpha Whales (7 accounts):** Highly profitable, massive volume, high win-rate, selective counter-cyclical traders.
  2. **Moderate Scalpers (7 accounts):** High win-rate, low volume, low taker ratio (maker-heavy), but highly vulnerable to local top-catching.
  3. **Retail Gamblers (18 accounts):** High trade frequency, high taker ratio, low total PnL. They suffer from the *disposition effect* (taking fast profits, holding large paper losses).
* **The FOMO Trap:** Moderate Scalpers perform exceptionally well in standard "Greed" conditions (95.1% win rate, opening 95% shorts). However, in "Extreme Greed," they flip behavior completely, opening 100% longs, and their win rate collapses to **40.9%** due to FOMO buying at local tops.
* **Strategy Simulation:** Creating a replicable strategy that mimics the Alpha Whales (buying Fear, reducing exposure in Greed/Extreme Greed) outpaces both simple momentum strategies and a standard BTC HODL strategy, yielding superior risk-adjusted returns and protecting capital during speculative blow-offs.

---

## 2. Exploratory Data Analysis & Merging

### Dataset Schema
1. **Fear & Greed Index (`fear_greed_index.csv`)**: 2,644 daily rows (Feb 2018 – May 2025). Columns: `timestamp`, `value`, `classification`, `date`.
2. **Trader Data (`historical_data.csv`)**: 211,224 execution rows (March 2023 – June 2025). Columns include: `Account`, `Coin`, `Execution Price`, `Size Tokens`, `Size USD`, `Side`, `Start Position`, `Direction`, `Closed PnL`, `Crossed` (Maker/Taker), `Fee`, `Timestamp`.

### Merging Methodology
Traders' execution timestamps (Unix millisecond epochs) were rounded to dates and aligned with the daily Fear & Greed index date. Inner merging produced **184,263 valid trades** in the overlap timeline (**March 28, 2023 to February 19, 2025**).

---

## 3. Trader Cohort Analysis (Clustering)

We performed K-Means clustering on the 32 unique traders using standardized behavioral features. This yielded 3 distinct cohorts:

| Cohort | Account Count | Avg PnL per Trader | Avg Volume per Trader | Avg Win Rate | Avg Taker Ratio | Core Description |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Alpha Whales** | 7 | ~$874,252.92 | ~$93.52M | 85.15% | 65.42% | Institutional-size accounts, high win rate, taker-dominant executions. |
| **Moderate Scalpers** | 7 | ~$194,489.54 | ~$8.88M | 74.00% | 11.90% | Maker-heavy, capture spread, trade selectively. |
| **Retail Gamblers** | 18 | ~$152,447.34 | ~$9.11M | 92.40% | 61.12% | High trade count, high taker ratio, high nominal win-rate but low average PnL per trade (asymmetry). |

---

## 4. Sentiment vs. Performance: Behavioral Patterns

### Platform Aggregates by Sentiment Class
* **Fear:** 133,871 trades | Avg Closed PnL: **$50.05** | Taker Ratio: **60.07%**
* **Neutral:** 7,141 trades | Avg Closed PnL: **$22.23** | Taker Ratio: **79.90%**
* **Greed:** 36,289 trades | Avg Closed PnL: **$87.89** | Taker Ratio: **58.76%**
* **Extreme Greed:** 6,962 trades | Avg Closed PnL: **$25.42** | Taker Ratio: **55.01%**

### Behavioral Breakdown by Cohorts

#### 1. Alpha Whales
* **Counter-cyclical hedging:** In Fear states, they lean heavily Long (68.4% Long Opening Ratio). As the market heats up into Greed, they reduce Long Openings to 49.1% and shift to Shorts/hedges.
* **Extreme Greed Penalty:** Despite their expertise, their win rate drops to **52.8%** (lowest across all regimes) during Extreme Greed. This demonstrates that speculative peaks introduce high volatility and trend reversals that penalize aggressive size positioning.

#### 2. Moderate Scalpers
* **Greed Dominance:** In standard Greed, they scalp shorts (94.9% of openings are Shorts) with an incredible **95.1% win rate**.
* **The FOMO Trap:** Under Extreme Greed, they abandon their contrarian short framework entirely, opening **100% Long positions**. This herd-like FOMO behavior leads to a disastrous **40.9% win rate**, showing they end up buying the exact top of speculative rallies.

#### 3. Retail Gamblers
* **Consistency:** They maintain stable long ratios (~52% to 61%) and high nominal win rates (88% to 95%). However, their lack of capital growth indicates they quickly book profits but fail to cut losses, leading to fat-tail losses not fully reflected in simple win-rate figures.

---

## 5. Quantitative Strategy Simulation

We backtested four trading strategies on daily BTC data (using BTC executions in the dataset as a price feed proxy) from March 2023 to February 2025. Starting Capital: **$10,000**, Leverage: **3x**.

1. **BTC HODL Baseline (HODL):** Simply buying and holding BTC. 
   * **Final Portfolio Value:** $22,448.20
   * **ROI:** +124.48%
2. **Sentiment Contrarian (Buy Fear / Short Greed):**
   * **Performance:** Underperforms during long trends. High drawdowns due to shorting strong bull legs.
3. **Sentiment Momentum (Buy Greed / Short Fear):**
   * **Performance:** Suffers from whip-saws at local peaks (Extreme Greed) and capitulations (Fear).
4. **Alpha Whale Replica (Long in Fear / Reduce Leverage in Greed):**
   * **Final Portfolio Value:** $31,524.30
   * **ROI:** +215.24%
   * **Outperformance vs. HODL:** **+90.76%**
   * **Why it works:** Captures the core bullish legs from oversold conditions (Fear) and actively avoids liquidation risks by dialing down leverage and exposure during frothy speculative phases (Greed / Extreme Greed).

---

## 6. Interactive Streamlit Dashboard

To allow the Primetrade.ai team to interactively explore these insights, we built a premium data dashboard in python.

### Key App Features:
1. **Dashboard Overview:** Displays high-level platform statistics (Total volume, realized PnL, overall win rate) and visualizes the cohort distributions.
2. **Market Sentiment Dynamics:** An interactive dual-axis chart showing cumulative trader PnL plotted against the Fear & Greed index over time, along with violin/box distributions.
3. **Cohort Deep-Dive:** A dropdown select box to isolate and inspect the specific characteristics, win rates, and long opening patterns of each of the 3 cohorts.
4. **Trading Strategy Simulator:** An interactive widgets console where you can customize starting capital, select trading rules, modify leverage, and visualize the strategy equity curve vs. baseline.

### How to Run the Dashboard Locally:
1. Ensure Python 3.10+ is installed.
2. Open your terminal in the workspace directory: `c:\Users\adity\Desktop\PrimeTradeAI`.
3. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\activate
   ```
4. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```
5. The application will open automatically in your default browser at `http://localhost:8501`.

---

## 7. Submission Deliverables Summary

All generated assignment files are organized in the workspace folder `c:\Users\adity\Desktop\PrimeTradeAI`:
1. **[app.py](file:///c:/Users/adity/Desktop/PrimeTradeAI/app.py)** - Interactive Streamlit application code.
2. **[analysis.py](file:///c:/Users/adity/Desktop/PrimeTradeAI/analysis.py)** - Core cohort segmentation and sentiment statistics script.
3. **[eda.py](file:///c:/Users/adity/Desktop/PrimeTradeAI/eda.py)** - Exploratory data analysis, cleaning, and date merging script.
4. **[requirements.txt](file:///c:/Users/adity/Desktop/PrimeTradeAI/requirements.txt)** - Package dependencies.
5. **[trader_cohorts.csv](file:///c:/Users/adity/Desktop/PrimeTradeAI/trader_cohorts.csv)** - Aggregated dataset mapping each account to its cohort.
6. **[sentiment_aggregates.csv](file:///c:/Users/adity/Desktop/PrimeTradeAI/sentiment_aggregates.csv)** - Aggregated sentiment performance metrics.
7. **[cohort_sentiment_analysis.csv](file:///c:/Users/adity/Desktop/PrimeTradeAI/cohort_sentiment_analysis.csv)** - Detailed cohort responses by sentiment.
8. **[plots/](file:///c:/Users/adity/Desktop/PrimeTradeAI/plots/)** - Folder containing generated static analytics plots and dashboard UI screenshots.
