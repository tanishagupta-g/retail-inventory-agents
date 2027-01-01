import pytest

from agents import CustomerAgent, StoreAgent, WarehouseAgent, SupplierAgent
from app import app
from simulation import InventorySimulation


def test_customer_demand_stays_in_range():
    customer = CustomerAgent(min_demand=10, max_demand=20)
    assert all(10 <= customer.generate_demand_signal() <= 20 for _ in range(100))


def test_customer_rejects_bad_range():
    with pytest.raises(ValueError):
        CustomerAgent(min_demand=20, max_demand=10)


def test_store_sell_records_lost_sales():
    store = StoreAgent(stock=10)
    assert store.sell(15) == 10
    assert store.stock == 0
    assert store.lost_sales == 5


def test_store_forecast_uses_moving_average():
    store = StoreAgent(stock=100, safety_stock=5)
    for demand in (30, 40, 50):
        store.sell(demand)
    assert store.forecast_demand() == 45


def test_restock_request_covers_forecast():
    store = StoreAgent(stock=20)
    assert store.create_restock_request(50)["quantity"] == 30


def test_warehouse_dispatch_deducts_stock_once():
    # Old code removed stock in handle_restock_request AND dispatch_stock.
    warehouse = WarehouseAgent(stock=50)
    request = {"item": "product", "quantity": 30}
    assert warehouse.can_fulfill(request)
    assert warehouse.dispatch_stock(request)["quantity"] == 30
    assert warehouse.stock == 20


def test_warehouse_shortfall_includes_buffer():
    warehouse = WarehouseAgent(stock=10, reorder_buffer=20)
    assert warehouse.shortfall({"item": "product", "quantity": 30}) == 40
    assert warehouse.shortfall({"item": "product", "quantity": 5}) == 0


def test_supplier_respects_capacity():
    supplier = SupplierAgent(capacity=25)
    assert supplier.fulfill_order({"item": "product", "quantity": 40})["stock"] == 25


def test_simulation_conserves_stock():
    sim = InventorySimulation(seed=42)
    start = sim.store.stock + sim.warehouse.stock
    sold = 0
    for _ in range(30):
        day = sim.step()
        sold += day["units_sold"]
        assert day["store_stock"] >= 0 and day["warehouse_stock"] >= 0
    end = sim.store.stock + sim.warehouse.stock
    assert end == start + sim.supplier.total_shipped - sold


def test_simulation_is_reproducible_with_seed():
    sim_a, sim_b = InventorySimulation(seed=7), InventorySimulation(seed=7)
    assert [sim_a.step() for _ in range(5)] == [sim_b.step() for _ in range(5)]


def test_state_carries_over_and_reset_clears_it():
    sim = InventorySimulation(seed=1)
    sim.step()
    sim.step()
    assert sim.day == 2
    assert sim.reset()["day"] == 0


def test_api_endpoints():
    client = app.test_client()
    assert client.get("/").status_code == 200
    client.post("/reset")
    day = client.post("/simulate").get_json()
    assert day["day"] == 1
    assert "events" in day
    assert client.get("/state").get_json()["day"] == 1
    assert client.post("/reset").get_json()["day"] == 0
