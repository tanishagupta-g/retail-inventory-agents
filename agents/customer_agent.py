import random


class CustomerAgent:
    """Generates daily customer demand for the store."""

    def __init__(self, min_demand=30, max_demand=60, rng=None):
        if min_demand < 0 or max_demand < min_demand:
            raise ValueError("Need 0 <= min_demand <= max_demand")
        self.min_demand = min_demand
        self.max_demand = max_demand
        self.rng = rng or random.Random()

    def generate_demand_signal(self):
        return self.rng.randint(self.min_demand, self.max_demand)
