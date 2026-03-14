from ibapi.client import *
from ibapi.wrapper import *

import pandas as pd
from datetime import datetime
import time
import threading
from strategy import DataFrequency

class IBKRHistoricalDataClient(EClient, EWrapper):
    def __init__(self):
        EClient.__init__(self, self)
        self.rows = []
        self.data = pd.DataFrame()
        self.done_event = threading.Event()
        self.contract = None

    def nextValidId(self, orderId: int) -> None:
        """
        Called automatically by IBKR upon successful connection.
        Stores the next valid order ID to use for placing orders.
        """
        self.orderId = orderId

    def nextId(self) -> int:
        """
        Increments and returns the next available order ID.
        Must be called once per order to ensure unique IDs.
        """
        self.orderId += 1
        return self.orderId
    
    def currentTime(self, time: int) -> None:
        """
        Callback triggered by reqCurrentTime().
        Prints the current IBKR server time as a Unix timestamp (ms).
        """
        print(f'Current time: {time}')

    # def error(self, reqId: int, errorCode: int, errorString: str, advancedOrderReject: str = None) -> None:
    #     """
    #     Callback triggered whenever IBKR sends an error or warning message.
    #     reqId: the request that caused the error (-1 for connection-level messages)
    #     errorCode: IBKR numeric code (2000-2999 = warnings, rest = errors)
    #     """
    #     print(f'reqId: {reqId}, errorCode: {errorCode}, errorString: {errorString}, orderReject: {advancedOrderReject}')

    def historicalData(self, reqId, bar):
        
        self.rows.append({
            "Ticker": self.contract.symbol,
            "Date": bar.date,
            "Open": bar.open,
            "High": bar.high,
            "Low": bar.low,
            "Close": bar.close,
            "Volume": bar.volume
        })
    
    def historicalDataEnd(self, reqId, start, end):
        print(f"Historical Data Ended for id {reqId}. Started at {start}, ending at {end}")
        self.data = pd.DataFrame(self.rows)
        self.done_event.set()

class IBKRHistoricalDataLoader():
    def __init__(self):
        self.client = IBKRHistoricalDataClient()
    
    def connect(self, host: str="127.0.0.1", port: int=7497, client_id: int=0) -> None:
        """
        Connects to the IBKR TWS or Gateway API using the specified host, port, and client ID.
        
        Parameters:
            host (str): The hostname or IP address of the IBKR API server (default: "127.0.0.1")
            port (int): The port number of the IBKR API server (default: 7497)
            client_id (int): The client ID for the API connection (default: 0)
        """
        self.client.connect(host, port, client_id)
        threading.Thread(target=self.client.run).start()
        time.sleep(1)
    
    def disconnect(self) -> None:
        """
        Disconnects from the IBKR API server and stops the client thread.
        """
        self.client.disconnect()

    def get_duration(self, start_date: datetime, end_date: datetime) -> str:
        """
        Helper method to calculate the duration string for historical data requests based on the start and end dates.
        
        Parameters:
            start_date (datetime): The starting date for the historical data.
            end_date (datetime): The ending date for the historical data.
        
        Returns:
            str: A duration string in the format "{N} S/D/W/M/Y", where N is the number of seconds/days/weeks/months/years between the start and end dates. The unit (S/D/W/M/Y) is determined based on the length of the duration:
            S	Seconds
            D	Day
            W	Week
            M	Month
            Y	Year
        """

        delta = end_date - start_date
        if delta.days > 365:
            return f"{delta.days // 365 + 1} Y"
        elif delta.days > 30:
            return f"{int(delta.days // 30.5) + 1} M"
        elif delta.days > 7:
            return f"{delta.days // 7 + 1} W"
        else:
            return f"{delta.days} D"
        
    def load_historical_data(self, start_date: datetime, end_date: datetime, tickers: list[str], data_frequency: DataFrequency) -> pd.DataFrame:
        """
        Loads historical data for the specified tickers and date range.
        
        Parameters:
            start_date (datetime): The starting date for the historical data.
            end_date (datetime): The ending date for the historical data.
            tickers (list[str]): A list of stock tickers to load data for (e.g., ["AAPL", "MSFT"]).
            data_frequency (DataFrequency): The frequency of historical data bars.
        Returns:
            pd.DataFrame: A DataFrame containing the historical data for the specified tickers and date range.
        """

        self.connect()

        duration = self.get_duration(start_date, end_date)
        print("duration", duration)

        end_date_str = end_date.strftime("%Y%m%d %H:%M:%S")
        print("end_date_str", end_date_str)

        data_freq_ibkr = self.convert_frequency_to_ibkr(data_frequency)
        print("data_freq_ibkr", data_freq_ibkr)

        for ticker in tickers:
            contract = self.create_contract(ticker)

            self.client.contract = contract

            self.client.reqHistoricalData(self.client.nextId(), contract, end_date_str, duration, data_freq_ibkr, "TRADES", 1, 1, False, [])

            self.client.done_event.wait()
            self.client.done_event.clear()

        self.disconnect()

        self.client.data["Date"] = pd.to_datetime(self.client.data["Date"])
        # Sort by date just in case
        self.client.data.sort_values(by="Date", inplace=True)
        ignored_rows = self.client.data[(self.client.data['Date'] < start_date)]
        print(f"Ignoring {len(ignored_rows)} rows before start_date:")
        print(ignored_rows)
        self.client.data = self.client.data[(self.client.data['Date'] >= start_date) & (self.client.data['Date'] < end_date)]


        return self.client.data
    
    @staticmethod
    def create_contract(ticker: str) -> Contract:
        """
        Helper method to create an IBKR Contract object for a given stock ticker.
        
        Parameters:
            ticker (str): The stock ticker symbol (e.g., "AAPL").
        Returns:
            Contract: An IBKR Contract object configured for the specified ticker.
        """
        contract = Contract()
        contract.symbol = ticker
        contract.secType = "STK"
        contract.currency = "USD"
        contract.exchange = "SMART"

        return contract
    
    @staticmethod
    def convert_frequency_to_ibkr(data_frequency: DataFrequency) -> str:
        """
        Converts DataFrequency to IBKR API format.
        
        Parameters:
            data_frequency (DataFrequency): The frequency object to convert.
        Returns:
            str: IBKR-formatted frequency string (e.g., "3 mins", "1 day").
        """
        if data_frequency is None:
            raise ValueError("data_frequency cannot be None")
        
        unit_map = {
            "MIN": "mins" if data_frequency.value > 1 else "min",
            "HOUR": "hours" if data_frequency.value > 1 else "hour",
            "DAY": "days" if data_frequency.value > 1 else "day",
            "WEEK": "weeks" if data_frequency.value > 1 else "week",
        }
        
        if data_frequency.unit not in unit_map:
            raise ValueError(f"Unknown frequency unit: {data_frequency.unit}")
        
        return f"{data_frequency.value} {unit_map[data_frequency.unit]}"


if __name__ == "__main__":
    loader = IBKRHistoricalDataLoader()
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    tickers = ["AAPL", "MSFT"]
    data_frequency = DataFrequency(1, "DAY")
    historical_data = loader.load_historical_data(start_date, end_date, tickers, data_frequency)
    print(historical_data.head())
