"""
Vectorised simulator used ONLY for tuning baselines (thousands of candidate
parameter settings x 100 episodes). It re-implements the day order of
environment/inventory_env.py with numpy; tests/test_fast_sim.py checks that it
matches the real environment exactly. All reported evaluation numbers come from
the real environment (evaluation/evaluate_policies.py), not from this file.
"""

import numpy as np

from baselines.rf_v2 import episode_examples
from baselines.time_aware_base_stock import target_level
from configs import experiment as cfg


def simulate(demands, order_fn, costs=None, horizon=cfg.HORIZON, lead_time=cfg.LEAD_TIME):
    """
    demands: (E, horizon) int array. order_fn(t, inv, pend) -> (E,) order quantities.
    Returns the mean (over episodes) 90-day reward and the per-episode rewards.
    """
    c = costs or cfg.COSTS
    E = demands.shape[0]
    inv = np.full(E, cfg.INITIAL_INVENTORY, dtype=np.int64)
    pend = np.zeros(E, dtype=np.int64)
    reward = np.zeros(E)
    for t in range(horizon):
        a = np.clip(np.asarray(order_fn(t, inv, pend)), 0, cfg.MAX_ORDER).astype(np.int64)
        executed = a if (t + lead_time) < horizon else np.zeros_like(a)
        d = demands[:, t]
        sales = np.minimum(inv, d)
        unmet = np.maximum(d - inv, 0)
        remaining = inv - sales
        reward += (c["selling_price"] * sales - c["order_cost"] * executed
                   - c["holding_cost"] * remaining - c["shortage_cost"] * unmet)
        inv = remaining + pend
        pend = executed
    return float(reward.mean()), reward


def static_order_fn(B):
    return lambda t, inv, pend: B - inv - pend


def time_aware_order_fn(scenario, params):
    def fn(t, inv, pend):
        return np.ceil(target_level(scenario, t, params)) - inv - pend
    return fn


def rf_v2_forecasts(model, demands, period=cfg.SEASONAL_PERIOD):
    """(E, horizon) forecasts. Forecasts depend only on past demand and the day,
    never on the policy's actions, so they can be computed once for all S values."""
    rows, E, H = [], demands.shape[0], demands.shape[1]
    for e in range(E):
        X, _ = episode_examples(demands[e], period)
        rows.append(np.asarray(X, dtype=np.float32))
    pred = np.maximum(0.0, model.predict(np.concatenate(rows)))
    return pred.reshape(E, H)


def rf_v2_order_fn(forecasts, safety_stock):
    def fn(t, inv, pend):
        return np.ceil(forecasts[:, t] + safety_stock) - inv - pend
    return fn
