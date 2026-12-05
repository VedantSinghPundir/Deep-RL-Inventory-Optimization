"""
Empirically calibrated demand (extension scenario "empirical").

Demand on episode day t is  NegBin(size r, mean mu[t mod 7])  independent given the weekday,
with (mu[0..6], r) fitted from one real M5 item-store series by analysis/m5_fit_demand.py.
Episode day 0 is a Monday. Nothing else about the environment (costs, lead time, actions,
dynamics) depends on this module.

"belief" = the fitted parameters. Model-based baselines (time-aware base-stock, DP, Random Forest
training data) use the belief. The simulated "world" that generates evaluation paths can differ
from the belief for sensitivity analyses:
  EMPIRICAL_WORLD_SCALE=1.1        multiplies every weekday mean (demand bias / lost-sales uplift)
  EMPIRICAL_PARAM_UNCERTAINTY=1    each path first draws (log mu, log r) ~ N(theta, cov) (parameter risk)
  EMPIRICAL_PARAMS=<file>          which fitted series to use (default data/empirical/active.json)
"""
import json
import os
from pathlib import Path

import numpy as np
from scipy.stats import nbinom

_REPO = Path(__file__).resolve().parent.parent
_cache = {}


def params_path():
    return Path(os.environ.get("EMPIRICAL_PARAMS", _REPO / "data" / "empirical" / "active.json"))


def load():
    p = params_path()
    key = (str(p), p.stat().st_mtime if p.exists() else None)
    if key not in _cache:
        if not p.exists():
            raise FileNotFoundError(f"{p} missing. Run: python analysis/m5_fit_demand.py primary && "
                                    "cp data/empirical/params/<series>.json data/empirical/active.json")
        _cache.clear()
        _cache[key] = json.loads(p.read_text())["belief"]
    return _cache[key]


def world_scale():
    return float(os.environ.get("EMPIRICAL_WORLD_SCALE", "1.0"))


def param_uncertainty():
    return os.environ.get("EMPIRICAL_PARAM_UNCERTAINTY", "0") == "1"


def belief_means():
    return np.asarray(load()["weekday_mean"], dtype=float)


def belief_size():
    return float(load()["nb_size"])


def belief_rate(day):
    """Fitted expected demand on episode day `day` (what a forecaster would use)."""
    return float(belief_means()[int(day) % 7])


def belief_pmf(day, dmax=140):
    mu, r = belief_rate(day), belief_size()
    p = nbinom.pmf(np.arange(dmax + 1), r, r / (r + mu))
    return p / p.sum()


def generate(horizon, seed):
    rng = np.random.default_rng(seed)
    b = load()
    theta = np.asarray(b["theta_log_means_and_log_size"], dtype=float)
    if param_uncertainty():
        theta = rng.multivariate_normal(theta, np.asarray(b["theta_cov"], dtype=float))
    mu = np.exp(theta[:7]) * world_scale()
    r = float(np.exp(theta[7]))
    means = mu[np.arange(horizon) % 7]
    return np.asarray(rng.negative_binomial(r, r / (r + means)), dtype=np.int64)
