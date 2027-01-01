import random

from agents import CustomerAgent, StoreAgent, WarehouseAgent, SupplierAgent


class InventorySimulation:
    """Runs the customer -> store -> warehouse -> supplier loop one day at a time.

    State carries over between days, so stock levels, demand history and lost
    sales build up as the simulation runs.
    """

    def __init__(self, seed=None):
        self.seed = seed
        self.reset()

    def reset(self):
        rng = random.Random(self.seed)
        self.customer = CustomerAgent(rng=rng)
        self.store = StoreAgent()
        self.warehouse = WarehouseAgent()
        self.supplier = SupplierAgent()
        self.day = 0
        return self.state()

    def step(self):
        self.day += 1
        events = []

        demand = self.customer.generate_demand_signal()
        sold = self.store.sell(demand)
        events.append(f"Customers wanted {demand}, store sold {sold}.")
        if sold < demand:
            events.append(f"Store ran out: {demand - sold} sales lost.")

        forecast = self.store.forecast_demand(demand)
        restocked = 0

        if self.store.check_stock(forecast):
            request = self.store.create_restock_request(forecast)
            events.append(f"Store requested {request['quantity']} units from the warehouse.")

            if not self.warehouse.can_fulfill(request):
                order_qty = self.warehouse.shortfall(request)
                supply = self.supplier.fulfill_order({"item": request["item"], "quantity": order_qty})
                self.warehouse.receive_stock(supply["stock"])
                events.append(f"Warehouse was short and received {supply['stock']} units from the supplier.")

            dispatched = self.warehouse.dispatch_stock(request)
            self.store.update_inventory(dispatched)
            restocked = dispatched["quantity"]
            events.append(f"Warehouse dispatched {restocked} units to the store.")
        else:
            events.append("Store stock covers the forecast; no restock needed.")

        return {
            **self.state(),
            "customer_demand": demand,
            "units_sold": sold,
            "forecasted_demand": forecast,
            "restocked": restocked,
            "events": events,
        }

    def state(self):
        return {
            "day": self.day,
            "store_stock": self.store.stock,
            "warehouse_stock": self.warehouse.stock,
            "lost_sales": self.store.lost_sales,
            "supplier_total_shipped": self.supplier.total_shipped,
        }
