"""
Random Forest (RF): the retained forecast-based inventory policy.

The internal module and serialized-artifact identifier remain ``rf_v2`` for
reproducibility. The retained implementation:
  * features include calendar information: day/90, sin and cos of 2*pi*day/30
    (the same time features the RL agent observes);
  * the target is TOTAL demand over the 3-day protection window (days t, t+1, t+2),
    truncated at the end of the season, instead of next-day demand * 3;
  * training windows start on day 0 and the first 7 days use the same zero-padded
    history the environment produces, so there is no train/test mismatch;
  * one forest per demand scenario, trained on its own seeds (SEED_RANGES["rf_train"]);
  * safety stock S is tuned on SEED_RANGES["baseline_tuning"], a different range.

Order rule:  order = clip(ceil(predicted_3day_demand + S) - inventory_position, 0, 40)
"""

import numpy as np

from configs import experiment as cfg
from environment.demand_generator import generate_demand

N_LAGS = 7
WINDOW = cfg.LEAD_TIME + 1      # days t, t+1, t+2
FEATURE_NAMES = (
    [f"lag{k}" for k in range(1, N_LAGS + 1)]   # lag1 = yesterday ... lag7
    + ["day_frac", "sin30", "cos30"]
)


def make_features(history_newest_first, day, period=cfg.SEASONAL_PERIOD):
    """Feature row for one decision. history is env.demand_history (newest first)."""
    lags = list(history_newest_first)[:N_LAGS]
    return np.array(
        lags + [
            day / cfg.HORIZON,
            np.sin(2 * np.pi * day / period),
            np.cos(2 * np.pi * day / period),
        ],
        dtype=np.float32,
    )


def episode_examples(demands, period=cfg.SEASONAL_PERIOD):
    """All (features, 3-day target) pairs of one episode, mimicking the environment."""
    horizon = len(demands)
    X, y = [], []
    for t in range(horizon):
        history = [int(demands[t - 1 - k]) if t - 1 - k >= 0 else 0 for k in range(N_LAGS)]
        X.append(make_features(history, t, period))
        y.append(float(np.sum(demands[t:t + WINDOW])))
    return X, y


def build_dataset(scenario, seeds):
    X, y = [], []
    for seed in seeds:
        demands = generate_demand(scenario, cfg.HORIZON, seed)
        xi, yi = episode_examples(demands, cfg.cycle_period(scenario))
        X.extend(xi)
        y.extend(yi)
    return np.asarray(X, dtype=np.float32), np.asarray(y, dtype=np.float32)


def rf_v2_order(model, safety_stock, day, history_newest_first, inventory, pending,
                max_order=cfg.MAX_ORDER, period=cfg.SEASONAL_PERIOD):
    feats = make_features(history_newest_first, day, period).reshape(1, -1)
    forecast = max(0.0, float(model.predict(feats)[0]))
    target = int(np.ceil(forecast + safety_stock))
    return int(np.clip(target - (inventory + pending), 0, max_order))
