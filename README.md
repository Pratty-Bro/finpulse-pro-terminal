# finpulse-pro-terminal
Institutional Market Intelligence & Technical Analytics for Top 20 NSE Listed Companies

## Overview
The **FinPulse Pro Terminal** is an institutional-grade financial intelligence dashboard designed to track, analyze, and visualize real-time market data, fundamental metrics, and technical indicators for the top 20 National Stock Exchange (NSE) listed equities. 

## Tech Stack
* **Language:** Python 3.10+
* **Framework:** Streamlit
* **Data Processing:** Pandas, NumPy
* **Data Visualization:** Plotly (Interactive Charts & Valuation Treemaps)
* **Data Source:** Yahoo Finance (`yfinance` API)
* **Database:** SQLite (Persistent local storage)
* **Version Control:** Git & GitHub

---

## Project Architecture & Data Pipeline
1. **Automated Data Scraping (`database.py`):** Fetches live prices, market capitalization, trailing P/E ratios, and historical price action from Yahoo Finance.
2. **Persistent Storage:** Data is stored and structured in a local SQLite database, ensuring fast retrieval without redundant API calls.
3. **Background Automation:** Configured via a cron job to update market data daily at 9:00 AM automatically.
4. **Interactive Dashboard (`app.py`):** Renders institutional-grade components, including interactive candlestick charts, custom diverging valuation heatmaps, a multi-parameter stock screener, and a scrolling marquee ticker.

---

## Setup & Installation Instructions

### 1. Clone the Repository
```bash
git clone [https://github.com/your-username/finpulse-pro-terminal.git](https://github.com/your-username/finpulse-pro-terminal.git)
cd finpulse-pro-terminal
