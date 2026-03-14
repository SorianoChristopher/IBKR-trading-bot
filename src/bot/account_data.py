from ibapi.client import *
from ibapi.wrapper import *

import time
import threading

from strategy import AccountData


class IBKRAccountClient(EClient, EWrapper):
    def __init__(self):
        EClient.__init__(self, self)
        self.data = {
            "AccountValue": {},
            "AccountTime": None
        }

    def error(self, reqId: int, errorTime, errorCode: int, errorString: str, advancedOrderReject: str = None) -> None:
        """
        Callback triggered whenever IBKR sends an error or warning message.
        reqId: the request that caused the error (-1 for connection-level messages)
        errorCode: IBKR numeric code (2000-2999 = warnings, rest = errors)
        """
        pass

    def nextValidId(self, orderId):
        self.start()

    def updatePortfolio(
        self,
        contract: Contract,
        position: float,
        marketPrice: float,
        marketValue: float,
        averageCost: float,
        unrealizedPNL: float,
        realizedPNL: float,
        accountName: str,
    ):
        print(
            "UpdatePortfolio.",
            "Symbol:",
            contract.symbol,
            "SecType:",
            contract.secType,
            "Exchange:",
            contract.exchange,
            "Position:",
            position,
            "MarketPrice:",
            marketPrice,
            "MarketValue:",
            marketValue,
            "AverageCost:",
            averageCost,
            "UnrealizedPNL:",
            unrealizedPNL,
            "RealizedPNL:",
            realizedPNL,
            "AccountName:",
            accountName,
        )

    def updateAccountValue(self, key: str, val: str, currency: str, accountName: str):
        self.data["AccountValue"][key] = {"value": val, "currency": currency}

    def updateAccountTime(self, timeStamp: str):
        self.data["AccountTime"] = timeStamp

    def accountDownloadEnd(self, accountName: str):
        pass

    def start(self):
        # Account number can be omitted when using reqAccountUpdates with single account structure
        self.reqAccountUpdates(True, "")

    def stop(self):
        self.reqAccountUpdates(False, "")
        self.done = True
        self.disconnect()


class IBKRAccountDataLoader:
    def __init__(self):
        self.client = IBKRAccountClient()

    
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
        time.sleep(.5)
    
    def disconnect(self) -> None:
        """
        Disconnects from the IBKR API server and stops the client thread.
        """
        self.client.disconnect()

    def prepare_account_data(self) -> dict:
        """
        Prepares the account data by extracting relevant information from the client's data dictionary.
        This method can be expanded to include additional processing or formatting as needed.
        
        Returns:
            dict: A dictionary containing the prepared account data, including balance and positions.
        """
        account_data = self.client.data
        balance = float(account_data["AccountValue"]["TotalCashValue"]["value"])
        positions = {
            key: value["value"]
            for key, value in account_data["AccountValue"].items()
            if key not in ["TotalCashValue", "NetLiquidation"]
        }
        return {"balance": balance, "positions": positions}

    def load_account_data(self) -> AccountData:
        """Loads account data from the IBKR API. This method blocks until the account data is fully loaded."""
        return AccountData(**self.prepare_account_data())

if __name__ == "__main__":
    loader = IBKRAccountDataLoader()
    loader.connect()
    time.sleep(1)
    account_data = loader.load_account_data()
    print(account_data)
    loader.disconnect()