# process.py
import pandas as pd
import numpy as np

def calculate_technical_indicators(df):
    """Calculates expert-level technical indicators including multi-scale momentum."""
    # Standard Indicators
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    df['RSI'] = 100 - (100 / (1 + (gain / loss)))
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = exp1 - exp2
    df['Upper_Band'] = df['Close'].rolling(window=20).mean() + 2 * df['Close'].rolling(window=20).std()
    df['Lower_Band'] = df['Close'].rolling(window=20).mean() - 2 * df['Close'].rolling(window=20).std()
    
    # Volatility Indicator (Average True Range)
    df['High-Low'] = df['High'] - df['Low']
    df['High-PrevClose'] = np.abs(df['High'] - df['Close'].shift())
    df['Low-PrevClose'] = np.abs(df['Low'] - df['Close'].shift())
    df['TrueRange'] = df[['High-Low', 'High-PrevClose', 'Low-PrevClose']].max(axis=1)
    df['ATR'] = df['TrueRange'].rolling(window=14).mean()
    
    # --- NEW: Multi-Scale Momentum Indicators ---
    df['ROC_5'] = ((df['Close'] - df['Close'].shift(5)) / df['Close'].shift(5)) * 100
    df['ROC_10'] = ((df['Close'] - df['Close'].shift(10)) / df['Close'].shift(10)) * 100
    df['ROC_20'] = ((df['Close'] - df['Close'].shift(20)) / df['Close'].shift(20)) * 100
    
    return df

def process_and_merge_data():
    print("--- Starting Expert Data Integration with Multi-Scale Features ---")
    
    try:
        stock_df = pd.read_csv('MARUTI.NS_full_history.csv', parse_dates=['Date'])
        sentiment_df = pd.read_csv('historical_news_sentiment.csv', parse_dates=['Date'])
    except FileNotFoundError as e:
        print(f"Error: {e}. Please run required scripts first.")
        return

    stock_df['Date'] = stock_df['Date'].dt.tz_localize(None)
    merged_df = pd.merge(stock_df, sentiment_df, on='Date', how='left')
    merged_df['avg_sentiment'].fillna(method='ffill', inplace=True)

    merged_df = calculate_technical_indicators(merged_df)
    
    merged_df.drop(columns=['High-Low', 'High-PrevClose', 'Low-PrevClose', 'TrueRange'], inplace=True)
    merged_df.dropna(inplace=True)
    
    output_filename = 'processed_data_final.csv'
    merged_df.to_csv(output_filename, index=False)
    
    print(f"\nFully integrated data with multi-scale features saved to {output_filename}")
    print("\n--- Sample of Final Expert Data ---")
    print(merged_df.tail())

if __name__ == "__main__":
    process_and_merge_data()
