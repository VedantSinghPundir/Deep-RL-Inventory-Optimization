"""
Time-aware base-stock: the stronger classical baseline for non-stationary demand.

Target inventory position on day t:

    B_t = sum of expected demand over days t .. t+L   (L = lead time, only days < 90)
          + max(S - taper_slope * max(0, t - taper_start), -inf)   [safety stock]

and the order is  clip(ceil(B_t) - (inventory + pending), 0, 40).

* "Expected demand" uses the *nominal* seasonal wave 20 + 6 sin(2 pi t / 30) for the
  seasonal scenarios and 20 otherwise. The wave's amplitude, period and phase are
  KNOWN to this policy (oracle profile). The RL agent and Random Forest must learn the same
  structure from data, so this baseline is the strict reference, not a like-for-like
  learner. The shock is not modelled (it is not observable in advance).
* The optional taper lowers the safety stock linearly near the end of the season,
  because stock left after day 89 is worthless. With taper_slope = 0 it is a plain
  seasonal base-stock.

S, taper_start and taper_slope are tuned on the baseline-tuning seeds
(evaluation/tune_baselines.py).
"""

import numpy as np

from configs import experiment as cfg


def _is_seasonal(scenario):
    return scenario in ("seasonal", "seasonal_shock")


def expected_rate(scenario, day):
    if scenario == "empirical":
        from environment import empirical_demand
        return empirical_demand.belief_rate(day)   # ESTIMATED rates from the fit, not an oracle
    if _is_seasonal(scenario):
        return max(
            0.01,
            cfg.SEASONAL_BASE
            + cfg.SEASONAL_AMPLITUDE * np.sin(2 * np.pi * day / cfg.SEASONAL_PERIOD),
        )
    return cfg.POISSON_MEAN   # both stationary and overdispersed have mean 20


def target_level(scenario, day, params, horizon=cfg.HORIZON, lead_time=cfg.LEAD_TIME):
    cover = sum(
        expected_rate(scenario, day + k)
        for k in range(lead_time + 1)
        if day + k < horizon
    )
    slope = params.get("taper_slope", 0.0)
    start = params.get("taper_start", horizon)
    safety = params["S"] - slope * max(0, day - start)
    return max(cover + safety, 0.0)


def time_aware_order(scenario, day, inventory, pending, params, max_order=cfg.MAX_ORDER):
    B = target_level(scenario, day, params)
    return int(np.clip(np.ceil(B) - inventory - pending, 0, max_order))


def time_aware_fn(scenario, params):
    """Vectorised form used by the exact evaluator in baselines/dp_optimal.py."""
    def fn(t, inv, pend):
        B = np.ceil(target_level(scenario, t, params))
        return np.clip(B - inv - pend, 0, cfg.MAX_ORDER)
    return fn
