import numpy as np
from sklearn.ensemble import RandomForestRegressor

from baselines.base_stock import base_stock_policy
from baselines.rf_v2 import build_dataset
from baselines.time_aware_base_stock import time_aware_order
from configs import experiment as cfg
from environment.demand_generator import generate_demand
from environment.inventory_env import InventoryEnv
from evaluation import fast_sim

SEEDS = list(range(7000, 7015))


def env_reward(scenario, seed, act):
    env = InventoryEnv(demand_scenario=scenario)
    env.reset(seed=seed)
    total = 0.0
    for _ in range(cfg.HORIZON):
        _, r, *_ = env.step(act(env))
        total += r
    return total


def demands_for(scenario):
    return np.stack([generate_demand(scenario, cfg.HORIZON, s) for s in SEEDS])


def test_static_base_stock_matches_environment():
    for scenario in cfg.SCENARIOS:
        _, fast = fast_sim.simulate(demands_for(scenario), fast_sim.static_order_fn(80))
        slow = [env_reward(scenario, s, lambda e: base_stock_policy(e.inventory, e.pending_order, 80))
                for s in SEEDS]
        np.testing.assert_allclose(fast, slow)


def test_time_aware_matches_environment_including_taper():
    params = {"S": 11, "taper_start": 70, "taper_slope": 2.0}
    for scenario in cfg.SCENARIOS:
        _, fast = fast_sim.simulate(demands_for(scenario), fast_sim.time_aware_order_fn(scenario, params))
        slow = [env_reward(scenario, s, lambda e: time_aware_order(
            scenario, e.day, e.inventory, e.pending_order, params)) for s in SEEDS]
        np.testing.assert_allclose(fast, slow)


def test_rf_v2_matches_environment():
    scenario = "seasonal_shock"
    X, y = build_dataset(scenario, range(8000, 8040))
    rf = RandomForestRegressor(n_estimators=10, max_depth=6, random_state=0).fit(X, y)
    d = demands_for(scenario)
    forecasts = fast_sim.rf_v2_forecasts(rf, d)
    _, fast = fast_sim.simulate(d, fast_sim.rf_v2_order_fn(forecasts, 10))

    from baselines.rf_v2 import rf_v2_order
    slow = [env_reward(scenario, s, lambda e: rf_v2_order(
        rf, 10, e.day, e.demand_history, e.inventory, e.pending_order)) for s in SEEDS]
    np.testing.assert_allclose(fast, slow)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
