from ibapi.client import *
from ibapi.wrapper import *
import time
import threading

class TestApp(EClient, EWrapper):
    def __init__(self):
        EClient.__init__(self, self)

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

    def error(self, reqId: int, errorTime: int, errorCode: int, errorString: str, advancedOrderReject: str) -> None:
        """
        Callback triggered whenever IBKR sends an error or warning message.
        reqId: the request that caused the error (-1 for connection-level messages)
        errorCode: IBKR numeric code (2000-2999 = warnings, rest = errors)
        """
        print(f'reqId: {reqId}, errorTime: {errorTime}, errorCode: {errorCode}, errorString: {errorString}, orderReject: {advancedOrderReject}')


    def contractDetails(self, reqId: int, contractDetails) -> None:
        """
        Callback triggered by reqContractDetails().
        Called once per matching contract
        """
        attrs = vars(contractDetails)
        # print("\n".join(f'{name}: {value}' for name, value in attrs.items()))
        print(contractDetails.contract)

    
app = TestApp()
app.connect("127.0.0.1", 7497, 0)

threading.Thread(target=app.run).start()
time.sleep(1)

# Stock
# my_contract = Contract()
# my_contract.symbol = "AAPL"
# my_contract.secType = "STK"
# my_contract.currency = "USD"
# my_contract.exchange = "SMART"
# my_contract.primaryExchange = "NASDAQ"

# Future
my_contract = Contract()
my_contract.symbol = "ES"
my_contract.secType = "FUT"
my_contract.currency = "USD"
my_contract.exchange = "CME"

app.reqContractDetails(app.nextId(), my_contract)
