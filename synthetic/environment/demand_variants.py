"""
Seasonal + shock demand with a configurable shock, for sensitivity tests
(Stage 6: shock size +6/+12/+24, unseen shock timing).

With defaults it reproduces environment/demand_generator.py exactly (tested in
tests/test_demand_variants.py). The RNG stream is consumed in the same order
even when shock_start is fixed, so the Poisson noise is paired across variants.
Feed the result to the environment with  env.reset(options={"fixed_demands": d}).
"""

import numpy as np


def seasonal_shock_demand(seed, horizon=90, shock_size=12.0, shock_length=5,
                          shock_start=None):
    rng = np.random.default_rng(seed)
    days = np.arange(horizon)
    rates = 20 + 6 * np.sin(2 * np.pi * days / 30)

    drawn_start = int(rng.integers(15, 71))   # always consumed, like the original
    start = drawn_start if shock_start is None else int(shock_start)

    shock = np.zeros(horizon)
    shock[start:min(start + shock_length, horizon)] = shock_size
    rates = np.maximum(0.01, rates + shock)
    return np.asarray(rng.poisson(lam=rates), dtype=np.int64)
