import pandas as pd
import sys, os

try:
    from bot.strategy import Strategy, Order, DataFrequency, AccountData
except ModuleNotFoundError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from strategy import Strategy, Order, DataFrequency, AccountData

class Momentum(Strategy):

    def __init__(self, window_size: int, data_frequency: DataFrequency = None):
        self.data = None
        self.yesterday = None
        self.window_size = window_size
        if data_frequency is None:
            data_frequency = DataFrequency(1, "DAY")  # default to daily
            print("WARNING: No data frequency provided for Momentum strategy. Defaulting to 1 DAY.")
        super().__init__(data_frequency=data_frequency, window_size=window_size)

    def compute_returns(self):
        self.data["Returns"] = self.data.groupby("Ticker")["Close"].transform(lambda x: x / x.shift(self.window_size) - 1)
        return self.data.dropna()
    
    def compute_largest(self):
        n = int(len(self.yesterday) * 0.3)
        topLong20 = self.yesterday.nlargest(n, "Returns")
        topShort20 = self.yesterday.nsmallest(n, "Returns")
        return topLong20, topShort20

    def get_orders(self, historical_data: pd.DataFrame, account_data: AccountData) -> list[Order]:
        self.data = historical_data.copy()
        #self.data.set_index("Date", inplace=True)
        self.data = self.compute_returns()
        self.yesterday = self.data
        #self.yesterday = self.data.sort_values(by="Date").groupby("Ticker").tail(1)
        topLong, topShort = self.compute_largest()

        orders = []
        for _, row in topLong.iterrows():
            orders.append(Order(ticker=row["Ticker"], action_type=1, quantity=1, order_type=1))
        for _, row in topShort.iterrows():
            orders.append(Order(ticker=row["Ticker"], action_type=-1, quantity=1, order_type=1))

        print(f"\nGenerated {len(orders)} order(s):")
        for order in orders:
            print(order)

        return orders


if __name__=="__main__":
    data = pd.read_csv("../../../data/data.csv")
    account_data = AccountData(balance=100000, positions={})  # empty placeholder

    momentum = Momentum(data)
    orders = momentum.get_orders(data, account_data)

    