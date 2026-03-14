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

        my_contract = Contract()
        my_contract.symbol = "AAPL"
        my_contract.secType = "STK"
        my_contract.exchange = "SMART"
        my_contract.currency = "USD"


        self.reqContractDetails(orderId, my_contract)

    def contractDetails(self, reqId: int, contractDetails: ContractDetails):
        print(contractDetails.contract)

        my_order = Order()
        my_order.orderId = reqId
        my_order.action = "BUY"
        my_order.orderType = "MKT"
        my_order.totalQuantity = 10
        my_order.tif = "DAY"

        self.placeOrder(reqId, contractDetails.contract, my_order)

    def openOrder(self, orderId: OrderId, contract: Contract, order: Order, orderState: OrderState):
        print(f"openOrder. orderid: {orderId}, contract: {contract}, order: {order}")

    def orderStatus(self, orderId: OrderId, status: str, filled: float, remaining: float, avgFillPrice: float, permId: int, parentId: int, lastFillPrice: float, clientId: int, whyHeld: str, mktCapPrice: float):
        print(f"orderStatus. orderid: {orderId}, status: {status}, filled: {filled}, remaining: {remaining}, avgFillPrice: {avgFillPrice}, permId: {permId}, parentId: {parentId}, lastFillPrice: {lastFillPrice}, clientId: {clientId}, whyHeld: {whyHeld}, mktCapPrice: {mktCapPrice}")

    def execDetails(self, reqId: int, contract: Contract, execution: Execution):
        print(f"execDetails. reqId: {reqId}, contract: {contract}, execution: {execution}")
    
app = TestApp()
app.connect("127.0.0.1", 7497, 1000)
app.run()

app.disconnect()
        



