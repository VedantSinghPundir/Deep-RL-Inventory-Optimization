"""
Non-RL policies behind one interface for the evaluation script.

    policy.begin_episode(demand_path)   # lets Random Forest batch its forecasts up front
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

from baselines.dp_optimal import DPResult
from baselines.time_aware_base_stock import time_aware_order
from configs import experiment as cfg
from evaluation.fast_sim import rf_v2_forecasts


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


class RandomForestPolicy:
    """Final Random Forest policy; frozen artifacts retain the internal ``rf_v2`` id."""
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


def load_tuning(tuning_dir, scenario):
    path = Path(tuning_dir) / f"{scenario}.json"
    if not path.exists():
        raise SystemExit(f"Missing {path}. Run: python -m evaluation.tune_baselines")
    return json.loads(path.read_text())


def build_baselines(names, scenario, tuning_dir, dp_dir):
    """Build retained classical methods: time_aware, rf, and dp.

    ``rf_v2`` remains an accepted compatibility alias because frozen tuning files,
    serialized models, and result rows use that identifier.
    """
    tuning = load_tuning(tuning_dir, scenario) if any(
        n in names for n in ("time_aware", "rf", "rf_v2")) else None
    out = []
    for n in names:
        if n == "time_aware":
            out.append(TimeAwareBaseStock(scenario, tuning["time_aware_base_stock"]))
        elif n in ("rf", "rf_v2"):
            if not tuning.get("rf_v2"):
                raise SystemExit(f"No Random Forest tuning for {scenario}; run train_rf_v2 then tune_baselines.")
            out.append(RandomForestPolicy(tuning["rf_v2"]["model"], tuning["rf_v2"]["safety_stock"], cfg.cycle_period(scenario)))
        elif n == "dp":
            if scenario == "seasonal_shock":
                out.append(DPOptimal(Path(dp_dir) / "dp_seasonal.npz", "dp_seasonal_ignoring_shock"))
            elif scenario == "empirical":
                out.append(DPOptimal(Path(dp_dir) / "dp_empirical.npz", "dp_fitted_model"))
            else:
                out.append(DPOptimal(Path(dp_dir) / f"dp_{scenario}.npz", "dp_optimal"))
        else:
            raise SystemExit(f"Unknown baseline '{n}'")
    return out
