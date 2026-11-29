# predict_action.py
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import StandardScaler
import yfinance as yf
import requests
import os
from dotenv import load_dotenv

# --- Helper function to calculate indicators ---
def calculate_technical_indicators(df):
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
    df['High-Low'] = df['High'] - df['Low']
    df['High-PrevClose'] = np.abs(df['High'] - df['Close'].shift())
    df['Low-PrevClose'] = np.abs(df['Low'] - df['Close'].shift())
    df['TrueRange'] = df[['High-Low', 'High-PrevClose', 'Low-PrevClose']].max(axis=1)
    df['ATR'] = df['TrueRange'].rolling(window=14).mean()
    df['ROC_5'] = ((df['Close'] - df['Close'].shift(5)) / df['Close'].shift(5)) * 100
    df['ROC_10'] = ((df['Close'] - df['Close'].shift(10)) / df['Close'].shift(10)) * 100
    df['ROC_20'] = ((df['Close'] - df['Close'].shift(20)) / df['Close'].shift(20)) * 100
    return df

def get_todays_action():
    print("--- Getting today's trading action from the RL Agent ---")
    
    # 1. Load the trained model
    try:
        # --- MODIFIED: Added compile=False to fix loading issue ---
        model = tf.keras.models.load_model("rl_model.h5", compile=False)
    except IOError:
        print("Error: rl_model.h5 not found. Please run rl_trader.py to train the agent first.")
        return

    # 2. Fetch latest data
    load_dotenv()
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")
    STOCK_SYMBOL = "MARUTI.NS"
    NEWS_KEYWORDS = '"Maruti Suzuki" OR "NEXA" OR "Brezza" OR "auto sales India"'
    
    # Fetch enough historical data to calculate all indicators
    stock_df = yf.Ticker(STOCK_SYMBOL).history(period="1y")
    
    # Fetch recent news for sentiment
    sentiment = 0.0
    if NEWS_API_KEY:
        try:
            news_url = (f'https://newsapi.org/v2/everything?q={NEWS_KEYWORDS}'
                        f'&language=en&sortBy=publishedAt&apiKey={NEWS_API_KEY}')
            response = requests.get(news_url)
            articles = response.json().get('articles', [])
            if articles:
                # Simple average sentiment of the top 5 most recent articles
                from nltk.sentiment.vader import SentimentIntensityAnalyzer
                import nltk
                try:
                    nltk.data.find('sentiment/vader_lexicon.zip')
                except LookupError:
                    nltk.download('vader_lexicon')
                sia = SentimentIntensityAnalyzer()
                sentiments = [sia.polarity_scores(a['title'])['compound'] for a in articles[:5] if a['title']]
                sentiment = np.mean(sentiments) if sentiments else 0.0
        except Exception as e:
            print(f"Warning: Could not fetch news. Using neutral sentiment. Error: {e}")

    # 3. Process the data
    stock_df = calculate_technical_indicators(stock_df)
    stock_df['avg_sentiment'] = sentiment # Apply the same recent sentiment to all recent data
    stock_df.dropna(inplace=True)
    
    # 4. Get the latest state
    features = ['Close', 'SMA_50', 'RSI', 'avg_sentiment', 'MACD', 'Upper_Band', 'Lower_Band', 'ATR', 'ROC_5', 'ROC_10', 'ROC_20']
    latest_state_df = stock_df[features].tail(1)
    
    # We need to scale this state just like the training data
    # Load the full training data to fit the scaler
    full_train_df = pd.read_csv('processed_data_final.csv')[features]
    scaler = StandardScaler().fit(full_train_df)
    
    scaled_state = scaler.transform(latest_state_df)
    
    # 5. Predict the action
    action_values = model.predict(scaled_state, verbose=0)
    action = np.argmax(action_values[0])
    
    action_map = {0: "HOLD", 1: "BUY", 2: "SELL"}
    
    print("\n=============================================")
    print(f"Agent's Recommended Action for Today: {action_map[action]}")
    print("=============================================")

if __name__ == "__main__":
    get_todays_action()
