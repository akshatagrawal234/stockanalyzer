# generate_sentiment.py
import pandas as pd
import numpy as np
import requests
import os
from dotenv import load_dotenv
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# --- Configuration ---
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_KEYWORDS = '"Maruti Suzuki" OR "NEXA" OR "Brezza" OR "auto sales India"'

def create_hybrid_sentiment_data(start_date='2018-01-01', end_date='2025-08-21'):
    """
    Generates a hybrid sentiment file by combining recent, real news
    sentiment with simulated historical sentiment.
    """
    print("--- Generating Hybrid Historical News Sentiment ---")

    # 1. Fetch and Process REAL Recent News
    print("Fetching real news from the last 30 days...")
    real_sentiment_df = None
    if NEWS_API_KEY:
        try:
            # Download VADER lexicon if needed
            try:
                nltk.data.find('sentiment/vader_lexicon.zip')
            except LookupError:
                nltk.download('vader_lexicon')
            sia = SentimentIntensityAnalyzer()

            # Fetch news
            news_url = (f'https://newsapi.org/v2/everything?q={NEWS_KEYWORDS}'
                        f'&language=en&sortBy=publishedAt&apiKey={NEWS_API_KEY}')
            response = requests.get(news_url)
            response.raise_for_status()
            articles = response.json().get('articles', [])
            
            if articles:
                news_df = pd.DataFrame(articles)
                news_df.dropna(subset=['title'], inplace=True)
                
                # Analyze sentiment
                news_df['sentiment_score'] = news_df['title'].apply(lambda title: sia.polarity_scores(title)['compound'])
                news_df['Date'] = pd.to_datetime(pd.to_datetime(news_df['publishedAt']).dt.date)
                
                # Aggregate daily sentiment
                daily_real_sentiment = news_df.groupby('Date')['sentiment_score'].mean().reset_index()
                daily_real_sentiment.rename(columns={'sentiment_score': 'avg_sentiment'}, inplace=True)
                real_sentiment_df = daily_real_sentiment
                print(f"Successfully processed {len(real_sentiment_df)} days of real news sentiment.")
        except Exception as e:
            print(f"Could not fetch or process real news. Proceeding with simulation only. Error: {e}")
    else:
        print("NEWS_API_KEY not found. Proceeding with simulation only.")

    # 2. Generate SIMULATED Historical Sentiment
    # Determine the date range for simulation
    simulation_end_date = pd.to_datetime(end_date)
    if real_sentiment_df is not None and not real_sentiment_df.empty:
        # End simulation the day before the first real news article
        simulation_end_date = real_sentiment_df['Date'].min() - pd.Timedelta(days=1)
    
    print(f"Simulating historical sentiment from {start_date} to {simulation_end_date.strftime('%Y-%m-%d')}...")
    
    dates = pd.to_datetime(pd.date_range(start=start_date, end=simulation_end_date))
    np.random.seed(42)
    sentiment_scores = np.random.normal(loc=0.05, scale=0.3, size=len(dates))
    sentiment_scores = np.clip(sentiment_scores, -1, 1)
    
    simulated_df = pd.DataFrame({'Date': dates, 'avg_sentiment': sentiment_scores})

    # 3. Combine and Save
    if real_sentiment_df is not None:
        final_df = pd.concat([simulated_df, real_sentiment_df], ignore_index=True)
    else:
        final_df = simulated_df
        
    final_df.sort_values('Date', inplace=True)
    
    output_filename = 'historical_news_sentiment.csv'
    final_df.to_csv(output_filename, index=False)
    
    print(f"\nSuccessfully generated hybrid sentiment file with {len(final_df)} days of data.")
    print(f"Saved to {output_filename}")

if __name__ == "__main__":
    create_hybrid_sentiment_data()
