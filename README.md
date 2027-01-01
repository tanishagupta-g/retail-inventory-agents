# retail-inventory-agents

Multi-agent simulation for optimizing retail inventory. Four AI agents handle demand forecasting, restocking, and warehouse-supplier coordination. Built for Hack the Future.

## How it works

Each click runs one simulated day:

1. **Customer agent** generates the day's demand.
2. **Store agent** sells what it can (unmet demand counts as lost sales), then forecasts tomorrow's demand from a moving average of recent days plus a safety buffer.
3. If store stock is below the forecast, the store asks the **warehouse agent** for enough units to cover it.
4. If the warehouse can't cover the request, it orders the shortfall plus a buffer from the **supplier agent**, then dispatches to the store.

State carries over from day to day, so you can watch stock levels, stockouts and supplier orders build up. **Reset** starts again from day 0.

## Project structure

```
app.py              Flask server and API
simulation.py       Runs the agent loop and keeps state between days
agents/             Customer, store, warehouse and supplier agents
frontend/           Dashboard (HTML, CSS, JS)
tests/              Pytest suite
```

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:8000.

Set `FLASK_DEBUG=1` to turn on debug mode, or `PORT` to use a different port.

## API

| Method | Path        | What it does                         |
|--------|-------------|--------------------------------------|
| POST   | `/simulate` | Run one day and return its results   |
| GET    | `/state`    | Current stock levels and totals      |
| POST   | `/reset`    | Restart the simulation from day 0    |

## Tests

```bash
python -m pytest
```
