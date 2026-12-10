print("PYTHON SCRIPT STARTING...") # Literally the first line
import sys
print("sys imported")
import os
print("os imported")
import pandas as pd
print("pandas imported")
import yfinance as yf
print("yfinance imported - If you don't see this, yfinance is the issue")

def calculate_rolling_averages(df):
    #df = pd.read_csv('rolling_sentiment.csv')
    df['3d_avg'] = df.groupby('ticker')['avg_sentiment'].transform(lambda x : x.rolling(3, min_periods=1).mean())
    df['10d_avg'] = df.groupby('ticker')['avg_sentiment'].transform(lambda x : x.rolling(10, min_periods=1).mean())
    df['30d_avg'] = df.groupby('ticker')['avg_sentiment'].transform(lambda x : x.rolling(30, min_periods=1).mean())
    df['60d_avg'] = df.groupby('ticker')['avg_sentiment'].transform(lambda x : x.rolling(60, min_periods=1).mean())
    df['90d_avg'] = df.groupby('ticker')['avg_sentiment'].transform(lambda x : x.rolling(90, min_periods=1).mean())

    return df 
    #tickers = df['ticker'].unique().tolist()
    #prices = yf.download(tickers, period='10d')['Close']

    #df.to_csv('sentiment_signals.csv', index=False)
    #print("Signals updated successfully.")



def process_data():
    print("Files currently in the folder:", os.listdir('.'))
    filename = 'rolling_sentiment.csv'


    # DEBUG: Check if the file even exists
    if not os.path.exists(filename):
        print(f"CRITICAL ERROR: {filename} does not exist!")
        return pd.DataFrame() # Return empty

    sentiment_df = pd.read_csv(filename, parse_dates=['date'])
    print(f"Read {len(sentiment_df)} rows from {filename}")

    # DEBUG: See how many rows we loaded
    print(f"Loaded {len(sentiment_df)} rows from rolling_sentiment.csv")
    
    if sentiment_df.empty:
        print("WARNING: sentiment_df is empty!")
        return sentiment_df


    tickers = sentiment_df['ticker'].unique().tolist()
    price_data = yf.download(tickers, period="90d", interval="1d")
    
    prices = price_data['Close'].stack().reset_index()
    prices.columns = ['date', 'ticker', 'close_price']
    volumes = price_data['Volume'].stack().reset_index()
    volumes.columns = ['date', 'ticker', 'volume']

    merged_df = pd.merge(sentiment_df, prices, on=['date', 'ticker'], how='left')
    merged_df = pd.merge(merged_df, volumes, on=['date', 'ticker'], how='left')

    merged_df = merged_df.sort_values(['ticker', 'date'])
    merged_df['close_price'] = merged_df.groupby('ticker')['close_price'].ffill()

    #merged_df.to_csv('sentiment_signals.csv', index=False)
    return merged_df

def generate_recommendations(df):
    periods = [
        ('90d_avg', 'Ticker_90_Day', '90_Day_Highest'),
        ('60d_avg', 'Ticker_60_Day', '60_Day_Highest'),
        ('30d_avg', 'Ticker_30_Day', '30_Day_Highest'),
        ('10d_avg', 'Ticker_10_Day', '10_Day_Highest'),
        ('3d_avg',  'Ticker_3_Day',  '3_Day_Highest'),
    ]

    today = df['date'].max()
    today_df = df[df['date'] == today]

    row = {'date': today.strftime('%Y-%m-%d') if hasattr(today, 'strftime') else str(today)}

    for avg_col, ticker_col, score_col in periods:
        if avg_col in today_df.columns and not today_df[avg_col].isna().all():
            idx = today_df[avg_col].idxmax()
            row[ticker_col] = today_df.loc[idx, 'ticker']
            row[score_col] = round(today_df.loc[idx, avg_col], 4)
        else:
            row[ticker_col] = None
            row[score_col] = None

    rec_df = pd.DataFrame([row])
    rec_df.to_csv('recommendations.csv', mode='a', header=not pd.io.common.file_exists('recommendations.csv'), index=False)
    print("Recommendations updated.")


if __name__ == "__main__":
    print("--- ENTERING MAIN BLOCK ---")
    
    # Check if the file from the Scraper actually exists
    if os.path.exists('rolling_sentiment.csv'):
        print("FOUND: rolling_sentiment.csv is present.")
        # Peek at the file size
        print(f"File Size: {os.path.getsize('rolling_sentiment.csv')} bytes")
    else:
        print("MISSING: rolling_sentiment.csv not found!")

    print("CALLING: process_data()...")
    raw_merged_df = process_data()
    
    print(f"RETURNED: raw_merged_df has {len(raw_merged_df)} rows")
    
    print("CALLING: calculate_rolling_averages()...")
    final_df = calculate_rolling_averages(raw_merged_df)
    
    print("SAVING: sentiment_signals.csv...")
    final_df.to_csv('sentiment_signals.csv', index=False)

    print("CALLING: generate_recommendations()...")
    generate_recommendations(final_df)
    print("FINISHED: Process complete.")




    