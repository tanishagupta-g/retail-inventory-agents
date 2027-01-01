from collections import deque


class StoreAgent:
    """Sells to customers, forecasts demand and asks the warehouse to restock."""

    def __init__(self, stock=50, safety_stock=5, history_size=5, item="product"):
        self.stock = stock
        self.safety_stock = safety_stock
        self.item = item
        self.history = deque(maxlen=history_size)
        self.lost_sales = 0

    def sell(self, demand):
        """Serve today's demand. Returns units sold; unmet demand is a lost sale."""
        sold = min(demand, self.stock)
        self.stock -= sold
        self.lost_sales += demand - sold
        self.history.append(demand)
        return sold

    def forecast_demand(self, signal=None):
        """Moving average of recent demand plus a safety buffer."""
        if signal is not None and not self.history:
            base = signal
        elif self.history:
            base = sum(self.history) / len(self.history)
        else:
            base = 0
        return round(base) + self.safety_stock

    def check_stock(self, forecast):
        return self.stock < forecast

    def create_restock_request(self, forecast):
        """Ask for enough to cover the forecast again."""
        return {"item": self.item, "quantity": max(forecast - self.stock, 0)}

    def update_inventory(self, incoming):
        self.stock += incoming["quantity"]
