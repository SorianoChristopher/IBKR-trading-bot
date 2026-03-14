from ibapi.client import *
from ibapi.wrapper import *
import time
import threading

from strategy import Order as Myorder

class OrderSenderClient(EClient, EWrapper):
    def __init__(self, order):
        EClient.__init__(self, self)
        self.order = order
        self.orderId = None
        self.done_event = threading.Event()

    def nextId(self) -> int:
        """
        Increments and returns the next available order ID.
        Must be called once per order to ensure unique IDs.
        """
        self.orderId += 1
        return self.orderId
    
    def nextValidId(self, orderId: int) -> None:
        """
        Called automatically by IBKR upon successful connection.
        Stores the next valid order ID to use for placing orders.
        """
        self.orderId = orderId

    def contractDetails(self, reqId: int, contractDetails: ContractDetails):
        print(contractDetails.contract)

        mapping = {1: "BUY", -1: "SELL"}
        my_order = Order()
        my_order.orderId = reqId
        my_order.action = mapping.get(self.order.action_type)
        my_order.orderType = "MKT"
        my_order.totalQuantity = 10
        my_order.tif = "DAY"

        self.placeOrder(reqId, contractDetails.contract, my_order)

    def openOrder(self, orderId: OrderId, contract: Contract, order: Order, orderState: OrderState):
        print(f"openOrder. orderid: {orderId}, contract: {contract}, order: {order}")
        

    def orderStatus(self, orderId: OrderId, status: str, filled: float, remaining: float, avgFillPrice: float, permId: int, parentId: int, lastFillPrice: float, clientId: int, whyHeld: str, mktCapPrice: float):
        print(f"orderStatus. orderid: {orderId}, status: {status}, filled: {filled}, remaining: {remaining}, avgFillPrice: {avgFillPrice}, permId: {permId}, parentId: {parentId}, lastFillPrice: {lastFillPrice}, clientId: {clientId}, whyHeld: {whyHeld}, mktCapPrice: {mktCapPrice}")
        if orderId == self.orderId:
            self.done_event.set()
    def execDetails(self, reqId: int, contract: Contract, execution: Execution):
        print(f"execDetails. reqId: {reqId}, contract: {contract}, execution: {execution}")

class OrderSender():
    def __init__(self, order):
        self.order = order
        self.client = OrderSenderClient(order)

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

        print(f"\n NEW ORDER: {self.order.ticker} \n")
        contract = self.create_contract(self.order.ticker)
        self.client.reqContractDetails(self.client.orderId, contract)

if __name__ == "__main__":
    orders = [Myorder("AAPL", 1,1, 1, -1), Myorder("MSFT", 1,1, 1, -1)]
    for order in orders:
        print(f"\n NEW ORDER: {order.ticker} \n")
        sender = OrderSender(order)
        sender.connect()
        sender.send_orders()
        sender.client.done_event.wait()
        sender.disconnect()
    


        