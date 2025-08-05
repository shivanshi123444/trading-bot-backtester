# prediction_model.py

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import matplotlib.pyplot as plt
from data_collector import download_stock_data, create_features

def create_lstm_dataset(data, look_back=60):
    """Creates a time-series dataset for the LSTM model."""
    X, y = [], []
    for i in range(len(data) - look_back - 1):
        X.append(data[i:(i + look_back), 0])
        y.append(data[i + look_back, 0])
    return np.array(X), np.array(y)

def train_and_predict(stock_data):
    """Trains an LSTM model and makes predictions."""
    data_to_predict = stock_data['Close'].values.reshape(-1, 1)
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data_to_predict)

    look_back = 60
    X, y = create_lstm_dataset(scaled_data, look_back)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))

    model = Sequential()
    model.add(LSTM(units=50, return_sequences=True, input_shape=(X.shape[1], 1)))
    model.add(Dropout(0.2))
    model.add(LSTM(units=50, return_sequences=False))
    model.add(Dropout(0.2))
    model.add(Dense(units=25))
    model.add(Dense(units=1))
    model.compile(optimizer='adam', loss='mean_squared_error')
    
    model.fit(X, y, epochs=25, batch_size=32, verbose=1,
              callbacks=[EarlyStopping(monitor='loss', patience=5)])

    predicted_price = model.predict(X)
    predicted_price = scaler.inverse_transform(predicted_price)
    
    # Plotting the results
    plt.figure(figsize=(14, 7))
    plt.plot(stock_data.index[look_back+1:], stock_data['Close'][look_back+1:], label='Actual Price')
    plt.plot(stock_data.index[look_back+1:], predicted_price, label='Predicted Price')
    plt.title('Stock Price Prediction')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.show()

    return model, scaler

if __name__ == '__main__':
    ticker = 'AAPL'
    start = '2020-01-01'
    end = '2024-01-01'
    stock_data = download_stock_data(ticker, start, end)
    stock_data = create_features(stock_data)
    train_and_predict(stock_data)