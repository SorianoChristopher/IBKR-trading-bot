from datetime import datetime
from account_data import IBKRAccountDataLoaderDummy
from dotenv import load_dotenv
from backtest import BackTest
from strategy import DataFrequency
from strategies.bollinger_bands import BollingBands
from strategies.momentum import Momentum
import os
import matplotlib.pyplot as plt

load_dotenv()


def main():
    data_frequency = DataFrequency(1, "DAY")
    window_size = 20
    strategy = Momentum(window_size, data_frequency)
    tickers = ["AAPL", "MSFT", "GOOG", "AMZN", "META"]

    account_data_loader = IBKRAccountDataLoaderDummy()  
    account_data = account_data_loader.load_account_data()  
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 6, 30)

    backtest = BackTest(strategy, start_date, end_date, account_data, tickers)

    backtest_results = backtest.run_backtest()
    print(backtest_results)
    
    # Analyze backtest results (e.g., plot equity curve, calculate performance metrics, etc.)
    # Plot balance over time
    plt.plot(backtest_results['date'], backtest_results['account_value'])
    plt.xlabel('Date')
    plt.ylabel('Account Value')
    plt.title('Backtest Results')
    plt.show()

if __name__ == "__main__":
    main()
