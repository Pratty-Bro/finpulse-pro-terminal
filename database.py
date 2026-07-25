import sqlite3
import yfinance as yf

# List of 20 Indian listed companies (NSE Tickers)
TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "BHARTIARTL.NS", "SBIN.NS", "ITC.NS", "HINDUNILVR.NS", "LTIM.NS",
    "TATAMOTORS.NS", "SUNPHARMA.NS", "MARUTI.NS", "HCLTECH.NS", "KOTAKBANK.NS",
    "NTPC.NS", "AXISBANK.NS", "TITAN.NS", "ADANIENT.NS", "GRAVITA.NS"
]

def init_db():
    conn = sqlite3.connect("finpulse.db")
    cursor = conn.cursor()
    
    # Fundamental summary table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            ticker TEXT PRIMARY KEY,
            name TEXT,
            price REAL,
            market_cap REAL,
            pe_ratio REAL,
            eps REAL
        )
    """)
    
    # Historical price data table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            ticker TEXT,
            date TEXT,
            close_price REAL,
            PRIMARY KEY (ticker, date)
        )
    """)
    
    conn.commit()
    conn.close()

def populate_db():
    conn = sqlite3.connect("finpulse.db")
    cursor = conn.cursor()
    
    print("Fetching stock market data via yfinance...")
    
    for symbol in TICKERS:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Extract fundamental metrics
            name = info.get("shortName", symbol)
            price = info.get("currentPrice") or info.get("regularMarketPrice") or 0.0
            mcap = info.get("marketCap", 0) / 1e7  # Convert to Crores
            pe = info.get("trailingPE", 0.0)
            eps = info.get("trailingEps", 0.0)
            
            cursor.execute("""
                INSERT OR REPLACE INTO stocks (ticker, name, price, market_cap, pe_ratio, eps)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (symbol, name, price, mcap, pe, eps))
            
            # Extract 1-year daily historical prices
            history = ticker.history(period="1y")
            for date, row in history.iterrows():
                date_str = date.strftime("%Y-%m-%d")
                close_p = float(row["Close"])
                cursor.execute("""
                    INSERT OR REPLACE INTO price_history (ticker, date, close_price)
                    VALUES (?, ?, ?)
                """, (symbol, date_str, close_p))
                
            print(f"✓ Inserted {symbol}")
        except Exception as e:
            print(f"✗ Failed {symbol}: {e}")
            
    conn.commit()
    conn.close()
    print("Database populated successfully!")

if __name__ == "__main__":
    init_db()
    populate_db()