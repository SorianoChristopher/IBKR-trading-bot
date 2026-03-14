import pandas as pd
import sys, os

try:
    from bot.strategy import Strategy, Order, DataFrequency, AccountData
except ModuleNotFoundError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from strategy import Strategy, Order, DataFrequency, AccountData

class BollingBands(Strategy):
    def __init__(self, window_size: int, data_frequency: DataFrequency = None):
        if data_frequency is None:
            data_frequency = DataFrequency(1, "DAY")  # default to daily
            print("WARNING: No data frequency provided for Bollinger Bands strategy. Defaulting to 1 DAY.")
        super().__init__(data_frequency=data_frequency, window_size=window_size)


    def compute_statistics(self):

        rolling_mean = pd.DataFrame(self.data.rolling(window=self.window_size)["Close"].mean().dropna()).rename(columns={"Close":"Mean"})
        standard_dev = pd.DataFrame(self.data.rolling(window=self.window_size)["Close"].std().dropna()).rename(columns={"Close":"Std"})

        return rolling_mean.merge(standard_dev, on="Date")

    def compute_bands(self):

        self.data["Up-bands"] = self.data["Mean"] + 2*self.data["Std"]
        self.data["Low-bands"] = self.data["Mean"] - 2*self.data["Std"]

        return self.data

    def compute_strategy(self):
        yesterday = self.data.sort_values(by="Date").groupby("Ticker").tail(1)

        
        self.data["Trade"] = "STAY"
        self.data.loc[self.data["Close"] > self.data["Up-bands"], "Trade"] = "SELL"
        self.data.loc[self.data["Close"] < self.data["Low-bands"], "Trade"] = "BUY"
        
        return self.data

    def get_orders(self, historical_data: pd.DataFrame, account_data: AccountData) -> list[Order]:
        self.data = historical_data.copy()
        #self.data.set_index("Date", inplace=True)
        self.data = self.data.merge(self.compute_statistics(), on="Date")
        self.data = self.compute_bands()
        result = self.compute_strategy()

        orders = []
        latest = result.sort_values(by="Date").groupby("Ticker").tail(1)
        for _, row in latest.iterrows():
            if row["Trade"] == "BUY":
                orders.append(Order(ticker=row["Ticker"], action_type=1, quantity=1, order_type=1))
            elif row["Trade"] == "SELL":
                orders.append(Order(ticker=row["Ticker"], action_type=-1, quantity=1, order_type=1))
        return orders


    
if __name__=="__main__":
    data = pd.read_csv("../../../data/data.csv")
    account_data = pd.DataFrame()  # empty placeholder

    bb = BollingBands(data)
    orders = bb.get_orders(data, account_data)

    print(f"\nGenerated {len(orders)} order(s):")
    for order in orders:
        print(order)
