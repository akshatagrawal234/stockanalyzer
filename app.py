# app.py
import uvicorn
from fastapi import FastAPI
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import load_model
import yfinance as yf
import requests
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import os
from dotenv import load_dotenv

# --- Initial Setup ---
# Load environment variables
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Initialize FastAPI app
app = FastAPI()

# --- Global Variables & Model Loading ---
# Load the trained model once when the server starts
try:
    model = load_model('predictor_model.h5')
    print("Model loaded successfully.")
except (IOError, ImportError) as e:
    print(f"Error loading model: {e}")
    model = None

# Initialize Sentiment Analyzer
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon')
sia = SentimentIntensityAnalyzer()

# Constants
STOCK_SYMBOL = "MARUTI.NS"
COMPANY_NAME = "Maruti Suzuki"
PREDICTION_DAYS = 150 # Must match the training script

# --- Helper Functions ---
def fetch_live_data():
    """Fetches the last ~200 days of stock data and recent news."""
    print("Fetching live data...")
    stock_ticker = yf.Ticker(STOCK_SYMBOL)
    # Fetch more than 150 days to ensure we have enough data after weekends/holidays
    stock_df = stock_ticker.history(period="200d")

    news_url = (f'https://newsapi.org/v2/everything?q="{COMPANY_NAME}"'
                f'&sortBy=publishedAt&language=en&apiKey={NEWS_API_KEY}')
    response = requests.get(news_url)
    news_data = response.json()
    news_df = pd.DataFrame(news_data.get('articles', []))
    
    return stock_df, news_df

def process_live_data(stock_df, news_df):
    """Processes live data in the same way as the training data."""
    print("Processing live data...")
    if news_df.empty:
        # If no news, create an empty sentiment column
        stock_df['avg_sentiment'] = 0
    else:
        news_df['sentiment_score'] = news_df['title'].fillna('').apply(
            lambda title: sia.polarity_scores(title)['compound']
        )
        news_df['Date'] = pd.to_datetime(news_df['publishedAt']).dt.tz_localize(None).dt.date
        daily_sentiment = news_df.groupby('Date')['sentiment_score'].mean()
        
        stock_df.index = stock_df.index.tz_localize(None).date
        stock_df = stock_df.join(daily_sentiment.rename('avg_sentiment')).fillna(0)

    return stock_df[['Close', 'avg_sentiment']]

# --- API Endpoints ---
# ADDED: Root endpoint for a welcome message
@app.get("/")
def read_root():
    """Provides a welcome message for the API root."""
    return {"message": "Stock Predictor API is running. Go to /predict to get a prediction."}


@app.get("/predict")
def predict_stock_price():
    """
    This endpoint fetches live data, processes it, and returns
    the predicted stock price for the next day.
    """
    if model is None:
        return {"error": "Model not loaded. Please check server logs."}

    # 1. Fetch live data
    stock_df, news_df = fetch_live_data()
    if stock_df.empty or len(stock_df) < PREDICTION_DAYS:
        return {"error": f"Not enough historical data available. Need at least {PREDICTION_DAYS} days."}

    # 2. Process the data
    processed_data = process_live_data(stock_df, news_df)
    
    # 3. Prepare the final input for the model
    # We need to scale the input data just like we scaled the training data
    scaler = MinMaxScaler(feature_range=(0, 1))
    # We fit the scaler on the full dataset to maintain consistency
    scaled_full_data = scaler.fit_transform(processed_data)
    
    # Get the last `PREDICTION_DAYS` from the scaled data
    last_sequence = scaled_full_data[-PREDICTION_DAYS:]
    model_input = np.array([last_sequence]) # Reshape for the model

    # 4. Make the prediction
    print("Making prediction...")
    prediction_scaled = model.predict(model_input)
    
    # 5. Inverse transform the prediction to get a real price
    # We need to create a dummy array with the same shape as the original data (2 features)
    # to inverse transform the single predicted value.
    dummy_array = np.zeros((1, processed_data.shape[1]))
    dummy_array[0, 0] = prediction_scaled[0, 0] # Put our prediction in the 'Close' price column
    
    prediction_unscaled = scaler.inverse_transform(dummy_array)
    predicted_price = float(prediction_unscaled[0, 0])
    
    # 6. Get the last known close price for context
    last_close_price = float(stock_df['Close'].iloc[-1])
    
    # Determine trend
    trend = "UP" if predicted_price > last_close_price else "DOWN"

    print(f"Prediction successful: {predicted_price}")
    return {
        "stock_symbol": STOCK_SYMBOL,
        "last_close_price": round(last_close_price, 2),
        "predicted_next_close_price": round(predicted_price, 2),
        "trend_prediction": trend
    }

# --- To run the server ---
if __name__ == "__main__":
    print("Starting FastAPI server...")
    # This will run the server on http://127.0.0.1:8001
    uvicorn.run(app, host="127.0.0.1", port=8002)
