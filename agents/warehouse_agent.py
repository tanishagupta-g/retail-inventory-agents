class WarehouseAgent:
    """Holds stock for the store and tops itself up from the supplier."""

    def __init__(self, stock=20, reorder_buffer=20):
        self.stock = stock
        self.reorder_buffer = reorder_buffer

    def can_fulfill(self, request):
        return self.stock >= request["quantity"]

    def shortfall(self, request):
        """Units to order from the supplier so the request can be met, plus a buffer."""
        missing = max(request["quantity"] - self.stock, 0)
        return missing + self.reorder_buffer if missing else 0

    def receive_stock(self, quantity):
        self.stock += quantity

    def dispatch_stock(self, request):
        quantity = min(request["quantity"], self.stock)
        self.stock -= quantity
        return {"item": request["item"], "quantity": quantity}
