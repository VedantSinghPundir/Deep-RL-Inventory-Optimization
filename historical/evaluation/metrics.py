"""Per-episode accounting that keeps every reward component, so any metric
(reward, profit, service level, ...) can be recomputed later without re-running."""

from configs import experiment as cfg

EPISODE_FIELDS = [
    "reward", "revenue", "order_cost", "holding_cost", "shortage_cost", "profit",
    "fill_rate", "stockout_days", "avg_inventory", "total_ordered",
    "total_demand", "total_sales",
]


class EpisodeAccumulator:
    """Feed it the `info` dict returned by InventoryEnv.step() each day."""

    def __init__(self, costs=None):
        self.c = costs or cfg.COSTS
        self.days = 0
        self.sales = 0
        self.demand = 0
        self.ordered = 0
        self.unmet_units = 0
        self.stockout_days = 0
        self.end_inventory_sum = 0

    def add(self, info):
        self.days += 1
        self.sales += info["sales"]
        self.demand += info["demand"]
        self.ordered += info["executed_order"]
        self.unmet_units += info["unmet"]
        self.stockout_days += int(info["unmet"] > 0)
        self.end_inventory_sum += info["end_inventory"]

    def result(self):
        c = self.c
        revenue = c["selling_price"] * self.sales
        order_cost = c["order_cost"] * self.ordered
        holding = c["holding_cost"] * self.end_inventory_sum
        shortage = c["shortage_cost"] * self.unmet_units
        return {
            "reward": revenue - order_cost - holding - shortage,
            "revenue": revenue,
            "order_cost": order_cost,
            "holding_cost": holding,
            "shortage_cost": shortage,
            "profit": revenue - order_cost - holding,
            "fill_rate": self.sales / self.demand if self.demand else 1.0,
            "stockout_days": self.stockout_days,
            "avg_inventory": self.end_inventory_sum / max(self.days, 1),
            "total_ordered": self.ordered,
            "total_demand": self.demand,
            "total_sales": self.sales,
        }
