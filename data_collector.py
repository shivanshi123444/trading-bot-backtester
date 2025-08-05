import yfinance as yf
import pandas as pd
import warnings

# Suppress the FutureWarning from yfinance to keep the output clean
warnings.filterwarnings("ignore", category=FutureWarning)

def download_stock_data(ticker, start_date, end_date):
    """
    Downloads historical stock data from Yahoo Finance and returns a DataFrame.
    """
    print(f"Downloading data for {ticker} from {start_date} to {end_date}...")
    data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True)
    if data.empty:
        raise ValueError("No data was downloaded. Please check the ticker and dates.")
    return data

def create_features(df):
    """
    Creates technical indicators (MA50 and MA200) and cleans the data.
    """
    print("Creating features and cleaning data...")
    # Calculate moving averages
    df['MA50'] = df['Close'].rolling(window=50).mean()
    df['MA200'] = df['Close'].rolling(window=200).mean()
    
    # Safely drop rows with NaN values and return the new DataFrame
    df = df.dropna()
    
    # Reset the index to be a simple integer index
    df = df.reset_index()
    
    return df

if __name__ == '__main__':
    ticker = 'AAPL'
    start = '2020-01-01'
    end = '2024-01-01'
    
    try:
        stock_data = download_stock_data(ticker, start, end)
        processed_data = create_features(stock_data)
        
        print("\nProcessed Data:")
        print(processed_data.head())
        print(f"\nDataFrame shape after processing: {processed_data.shape}")
        
    except ValueError as e:
        print(f"An error occurred: {e}")