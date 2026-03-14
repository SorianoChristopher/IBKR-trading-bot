from datetime import datetime, timedelta
from dotenv import load_dotenv
from backtest import BackTest
from strategy import DataFrequency, AccountData
from strategies.bollinger_bands import BollingBands
from strategies.momentum import Momentum
import threading
import os
import pandas as pd
from orderSender import OrderSender

import time

from historical_data import IBKRHistoricalDataLoader

class IBKRAccountDataLoaderDummy:
    def __init__(self):
        pass

    def load_account_data(self):

        account_data = AccountData(
            balance=1000000.0,
            positions={}
        )

        return account_data

class TradingBot():
    def __init__(self, data_frequency, window_size, strategy, tickers, start_date, end_date):

        self.account_data_loader = IBKRAccountDataLoaderDummy()  
        self.account_data = self.account_data_loader.load_account_data()

        self.data_frequency = data_frequency
        self.window_size = window_size
        self.strategy = strategy
        self.tickers = tickers
        self.start_date = start_date
        self.end_date = end_date

        self.data_loader = IBKRHistoricalDataLoader()
        self.historical_data = self.data_loader.load_historical_data(self.start_date, self.end_date, self.tickers, self.strategy.data_frequency)
        print(f"Loaded historical data with {len(self.historical_data)} rows")
        print(f"Head: {self.historical_data.head(20)}")
    
    def run_trading_bot(self):
        # Generate orders based on the strategy and the current data window
        orders = self.strategy.get_orders(self.historical_data, self.account_data)
        
        for order in orders:
            sender = OrderSender(order)
            sender.connect()
            sender.send_orders()
            sender.client.done_event.wait()
            sender.disconnect()


def main():
    data_frequency = DataFrequency(1, "DAY")
    window_size = 20
    strategy = Momentum(window_size, data_frequency)
    tickers = ["AAPL", "MSFT", "GOOG", "AMZN", "META"]
     
    # end date is yesterday

    end_date = pd.Timestamp.today().normalize() - pd.tseries.offsets.BDay(1)
    start_date = end_date - pd.tseries.offsets.BDay(window_size+2)

    trading_bot = TradingBot(data_frequency, window_size, strategy, tickers, start_date, end_date)

    trading_bot.run_trading_bot()

if __name__ == "__main__":

    load_dotenv()
    main()
