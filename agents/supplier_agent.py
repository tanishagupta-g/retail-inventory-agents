class SupplierAgent:
    """Fills warehouse orders. Capacity limits how much can ship in one order."""

    def __init__(self, capacity=100):
        self.capacity = capacity
        self.total_shipped = 0

    def fulfill_order(self, request):
        quantity = min(request["quantity"], self.capacity)
        self.total_shipped += quantity
        return {"item": request["item"], "stock": quantity}
