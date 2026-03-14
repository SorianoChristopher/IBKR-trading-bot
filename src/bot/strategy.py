
from abc import ABC, abstractmethod
import pandas as pd
from enum import Enum

class Order():
    """
    Represents a single trade order with all necessary details for execution.
    
    Attributes:
        - ticker (str): The stock or asset symbol (e.g., "AAPL")
        - action_type (int): The type of action to perform (1 for buy, -1 for sell)
        - quantity (float): The quantity of shares to trade
        - order_type (int): The type of order (1 for market order, 2 for limit order)
        - limit_price (float): The price at which to place a limit order. Default is -1 for no limit (market order).
    """

    def __init__(self, ticker: str, action_type: int, quantity: float, order_type: int, limit_price: float=-1):
        self.ticker = ticker
        self.action_type = action_type
        self.quantity= quantity
        self.order_type = order_type
        self.limit_price = limit_price

    def __str__(self):
        return f"Order(ticker={self.ticker}, action_type={self.action_type}, quantity={self.quantity}, order_type={self.order_type}, limit_price={self.limit_price})"
    
    def get_order_details(self):
        """
        Returns a dictionary containing all order details for easy access and processing.
        """
        return {
            "ticker": self.ticker,
            "action_type": self.action_type,
            "quantity": self.quantity,
            "order_type": self.order_type,
            "limit_price": self.limit_price
        }

class AccountData():
    """
    Represents the current account information such as cash balance, positions, etc. This class can be expanded with additional attributes as needed.
    
    Attributes:
        - balance (float): The current cash balance in the account.
        - positions (dict): A dictionary mapping ticker symbols to the quantity of shares currently held (e.g., {"AAPL": 100, "MSFT": 50}).
    """

    def __init__(self, balance: float, positions: dict):
        self.balance = balance
        self.positions = positions

    def __str__(self):
        return f"AccountData(balance={self.balance}, positions={self.positions})"

    def get_account_details(self):
        """
        Returns a dictionary containing all account details for easy access and processing.
        """
        return {
            "balance": self.balance,
            "positions": self.positions
        }
    
    def estimate_account_value(self, current_prices: dict) -> dict:
        """
        Estimates the total account value by summing the cash balance and the market value of all positions based on current prices.
        
        Parameters:
            - current_prices (dict): A dictionary mapping ticker symbols to their current market price (e.g., {"AAPL": 150.0, "MSFT": 250.0}).
        Returns:
            - dict: A dictionary containing the estimated total account value and a breakdown of the value of each position.
        """
        total_value = self.balance
        position_values = {}
        for ticker, quantity in self.positions.items():
            if ticker in current_prices:
                value = quantity * current_prices[ticker]
                total_value += value
                position_values[ticker] = value
            else:
                print(f"Warning: Current price for {ticker} not provided. Skipping valuation for this position.")

        return {
            "total_value": total_value,
            "position_values": position_values
        }

class DataFrequency:
    """
    Represents data frequency as a numeric value and unit.
    
    Attributes:
        - value (int): The numeric frequency (e.g., 3, 5, 1)
        - unit (str): The unit of time - one of: "DAY", "WEEK", "MIN", "HOUR"
    """
    
    VALID_UNITS = {"DAY"}
    
    def __init__(self, value: int, unit: str):
        if unit not in self.VALID_UNITS:
            print(f"WARNING: Data frequency unit other than 'DAY' is not currently supported.")
            raise ValueError(f"Unit must be one of {self.VALID_UNITS}, got '{unit}'")
        self.value = value
        self.unit = unit
    
    def __str__(self):
        return f"{self.value} {self.unit}"
    
    def __repr__(self):
        return f"DataFrequency({self.value}, '{self.unit}')"
    
    def to_minutes(self) -> float:
        """Converts the frequency to minutes."""
        unit_to_minutes = {
            "MIN": 1,
            "HOUR": 60,
            "DAY": 24 * 60,
            "WEEK": 7 * 24 * 60,
        }
        return self.value * unit_to_minutes[self.unit]

class Strategy(ABC):
    def __init__(self, data_frequency: DataFrequency = None, window_size: int = None):
        """
        Parameters:
            - data_frequency: DataFrequency object specifying the required frequency, or None if not applicable
            - window_size: Size of rolling window for strategies that use it, or None if not applicable
        """
        self.data_frequency = data_frequency
        self.window_size = window_size

    @abstractmethod
    def get_orders(self, historical_data: pd.DataFrame, account_data: AccountData) -> list[Order]:
        """
        Abstract method to generate a list of trade orders based on historical market data and current account data.
        Defines the financial strategy.
        
        Parameters:
            - historical_data (pd.DataFrame): A DataFrame containing historical price and volume data for relevant assets.
            - account_data (AccountData): An instance of AccountData containing current account information such as cash balance, positions, etc.
        Returns:
            - list[Order]: A list of Order objects representing the trades to be executed.
        """
        pass