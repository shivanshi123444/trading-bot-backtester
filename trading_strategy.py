import backtrader as bt
import pandas as pd
import yfinance as yf

class MLStrategy(bt.Strategy):
    """A simple MA crossover strategy—at least one line or method must be inside the class."""
    def __init__(self):
        self.ma = bt.indicators.SimpleMovingAverage(self.data.close, period=50)
        self.cross = bt.indicators.CrossOver(self.data.close, self.ma)

    def next(self):
        if not self.position and self.cross > 0:
            self.buy()
        elif self.position and self.cross < 0:
            self.sell()

def download_stock_data(ticker, start, end):
    df = yf.download(ticker, start=start, end=end, auto_adjust=True)
    return df

def create_features(df):
    df['MA50'] = df['Close'].rolling(50).mean()
    df['MA200'] = df['Close'].rolling(200).mean()
    df.dropna(inplace=True)
    return df

if __name__ == "__main__":
    cerebro = bt.Cerebro()
    cerebro.addstrategy(MLStrategy)

    df = download_stock_data('AAPL', '2020-01-01', '2024-01-01')
    df = create_features(df)

    # Clean column names to avoid tuple/MultiIndex error:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)
    df.columns = [
        col[0] if isinstance(col, tuple) else col
        for col in df.columns
    ]

    data_feed = bt.feeds.PandasData(dataname=df)
    cerebro.adddata(data_feed)

    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001)

    print('Starting Portfolio Value: %.2f' % cerebro.broker.getvalue())
    cerebro.run()
    print('Final Portfolio Value: %.2f' % cerebro.broker.getvalue())
    cerebro.plot(style='candlestick')
