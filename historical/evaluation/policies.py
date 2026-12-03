"""
Non-RL policies behind one interface for the evaluation script.

    policy.begin_episode(demand_path)   # lets RF-V2 batch its forecasts up front
    policy.act(obs, env) -> int         # order quantity for the current day

`begin_episode` receives the episode's demand path ONLY so that forecasts can be
computed in one batch. Every forecast for day t uses features built from demands
before day t plus the calendar (tests/test_rf_v2.py checks this equals the
step-by-step computation from env.demand_history).
"""

import json
from pathlib import Path

import joblib
import numpy as np

from baselines.base_stock import base_stock_policy
from baselines.dp_optimal import DPResult
from baselines.time_aware_base_stock import time_aware_order
from configs import experiment as cfg
from evaluation.fast_sim import rf_v2_forecasts


class StaticBaseStock:
    name = "static_base_stock"

    def __init__(self, B):
        self.B = B
        self.params = {"B": B}

    def begin_episode(self, demands):
        pass

    def act(self, obs, env):
        return base_stock_policy(env.inventory, env.pending_order, self.B)


class TimeAwareBaseStock:
    name = "time_aware_base_stock"

    def __init__(self, scenario, params):
        self.scenario = scenario
        self.params = {k: params[k] for k in ("S", "taper_start", "taper_slope")}

    def begin_episode(self, demands):
        pass

    def act(self, obs, env):
        return time_aware_order(self.scenario, env.day, env.inventory,
                                env.pending_order, self.params)


class RFv1:
    """The original forecast baseline, unchanged in logic (stationary-trained, no calendar
    features, next-day forecast x 3 + safety stock). Forecasts are batched per episode;
    tests/test_policies.py checks the orders equal baselines/rf_policy.py step by step."""
    name = "rf_v1"

    def __init__(self, model_path, safety_stock=12, coverage_days=3):
        self.model = joblib.load(model_path)
        self.safety_stock = safety_stock
        self.coverage_days = coverage_days
        self.params = {"safety_stock": safety_stock, "coverage_days": coverage_days,
                       "model": str(model_path)}
        self._pred = None

    def begin_episode(self, demands):
        d = np.asarray(demands)
        feats = np.zeros((len(d), 7), dtype=np.float32)
        for t in range(len(d)):
            newest_first = [d[t - 1 - k] if t - 1 - k >= 0 else 0 for k in range(7)]
            feats[t] = newest_first[::-1]          # oldest first, as RF-V1 was trained
        self._pred = np.maximum(0.0, self.model.predict(feats))

    def act(self, obs, env):
        target = int(np.ceil(self.coverage_days * self._pred[env.day] + self.safety_stock))
        return int(np.clip(target - (env.inventory + env.pending_order), 0, cfg.MAX_ORDER))


class RFv2:
    name = "rf_v2"

    def __init__(self, model_path, safety_stock, period=cfg.SEASONAL_PERIOD):
        self.model = joblib.load(model_path)
        self.period = period
        self.S = safety_stock
        self.params = {"safety_stock": safety_stock, "model": str(model_path)}
        self._forecast = None

    def begin_episode(self, demands):
        self._forecast = rf_v2_forecasts(self.model, np.asarray(demands)[None, :], self.period)[0]

    def act(self, obs, env):
        target = int(np.ceil(self._forecast[env.day] + self.S))
        return int(np.clip(target - (env.inventory + env.pending_order), 0, cfg.MAX_ORDER))


class DPOptimal:
    def __init__(self, npz_path, name):
        self.result = DPResult.load(npz_path)
        self.name = name
        self.params = {"table": str(npz_path), "exact_value": self.result.value}

    def begin_episode(self, demands):
        pass

    def act(self, obs, env):
        return self.result.action(env.day, env.inventory, env.pending_order)


class ConstantOrder:
    def __init__(self, q=20):
        self.q = q
        self.name = f"always_order_{q}"
        self.params = {"q": q}

    def begin_episode(self, demands):
        pass

    def act(self, obs, env):
        return self.q


def load_tuning(tuning_dir, scenario):
    path = Path(tuning_dir) / f"{scenario}.json"
    if not path.exists():
        raise SystemExit(f"Missing {path}. Run: python -m evaluation.tune_baselines")
    return json.loads(path.read_text())


def build_baselines(names, scenario, tuning_dir, rf_v1_model, dp_dir):
    """names subset of: static_base_stock time_aware rf_v1 rf_v2 dp always20"""
    tuning = load_tuning(tuning_dir, scenario) if any(
        n in names for n in ("static_base_stock", "time_aware", "rf_v2")) else None
    out = []
    for n in names:
        if n == "static_base_stock":
            out.append(StaticBaseStock(tuning["static_base_stock"]["B"]))
        elif n == "time_aware":
            out.append(TimeAwareBaseStock(scenario, tuning["time_aware_base_stock"]))
        elif n == "rf_v1":
            out.append(RFv1(rf_v1_model, tuning["rf_v1"]["safety_stock"] if tuning else 12))
        elif n == "rf_v2":
            if not tuning.get("rf_v2"):
                raise SystemExit(f"No RF-V2 tuning for {scenario}; run train_rf_v2 then tune_baselines.")
            out.append(RFv2(tuning["rf_v2"]["model"], tuning["rf_v2"]["safety_stock"], cfg.cycle_period(scenario)))
        elif n == "dp":
            if scenario == "seasonal_shock":
                out.append(DPOptimal(Path(dp_dir) / "dp_seasonal.npz", "dp_seasonal_ignoring_shock"))
            elif scenario == "empirical":
                out.append(DPOptimal(Path(dp_dir) / "dp_empirical.npz", "dp_fitted_model"))
            else:
                out.append(DPOptimal(Path(dp_dir) / f"dp_{scenario}.npz", "dp_optimal"))
        elif n == "always20":
            out.append(ConstantOrder(20))
        else:
            raise SystemExit(f"Unknown baseline '{n}'")
    return out
