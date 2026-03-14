from ibapi.client import *
from ibapi.wrapper import *
import time
import threading

from strategy import Order as Myorder

class SendOrders(EClient, EWrapper):
    def __init__(self, orders):
        EClient.__init__(self, self)
        self.orders = orders
        self.orderId = None

    def nextValidId(self, orderId: int) -> None:
        """
        Called automatically by IBKR upon successful connection.
        Stores the next valid order ID to use for placing orders.
        """

        self.orderId = orderId

        self.send_orders()
        #self.reqContractDetails(orderId, my_contract)
    
    def nextId(self) -> int:
        """
        Increments and returns the next available order ID.
        Must be called once per order to ensure unique IDs.
        """
        self.orderId += 1
        return self.orderId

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

    def create_contract(self, ticker: str) -> Contract:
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
    
    def send_orders(self):

        for order in self.orders: 
            print(f"\n NEW ORDER: {order.ticker} \n")
            contract = self.create_contract(order.ticker)
            self.reqContractDetails(self.orderId, contract)
            self.nextId()
            print(f"\n NEW ORDER: {order.ticker} \n")


if __name__ == "__main__":
    orders = [Myorder("AAPL", 1,1, 1, -1), Myorder("MSFT", 1,1, 1, -1)]
    app = SendOrders(orders)
    app.connect("127.0.0.1", 7497, 1000)
    app.run()
    print("after run")
    app.disconnect()


    #send_order_obj.send_orders(app)


"""app = TestApp()
app.connect("127.0.0.1", 7497, 1000)
app.run()

app.disconnect()"""
        



