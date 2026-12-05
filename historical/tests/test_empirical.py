"""Tests for the extension scenario "empirical" (uses data/empirical/active.json)."""
import os
import numpy as np
import pytest

from baselines.dp_optimal import evaluate_policy_exact, make_pmf_fn
from baselines.rf_v2 import episode_examples
from baselines.time_aware_base_stock import time_aware_fn
from configs import experiment as cfg
from environment import empirical_demand as ed
from environment.demand_generator import generate_demand
from environment.inventory_env import InventoryEnv
from evaluation import fast_sim
from evaluation.evaluate_policies import run_episode
from evaluation.policies import TimeAwareBaseStock

pytestmark = pytest.mark.skipif(not ed.params_path().exists(), reason="run analysis/m5_fit_demand.py first")


def test_original_scenarios_unchanged():
    assert InventoryEnv("stationary").cycle_period == 30
    assert InventoryEnv("seasonal_shock").cycle_period == 30
    assert cfg.SCENARIOS == ("stationary", "overdispersed", "seasonal_shock")
    assert InventoryEnv("empirical").cycle_period == 7
    assert np.array_equal(generate_demand("stationary", 90, 5), np.random.default_rng(5).poisson(20, 90))


def test_environment_constants_not_changed_for_empirical():
    e = InventoryEnv("empirical")
    assert (e.horizon, e.lead_time, e.action_space.n, e.observation_space.shape) == (90, 2, 41, (12,))
    assert (e.selling_price, e.order_cost, e.holding_cost, e.shortage_cost) == (20.0, 10.0, 0.5, 5.0)


def test_generator_matches_fitted_weekday_means_and_is_reproducible():
    d = np.stack([generate_demand("empirical", 90, s) for s in range(3000)])
    mu = ed.belief_means()
    for k in range(7):
        assert abs(d[:, k::7].mean() - mu[k]) < 0.3
    assert np.array_equal(generate_demand("empirical", 90, 7), generate_demand("empirical", 90, 7))
    assert d.dtype == np.int64 and d.min() >= 0


def test_world_scale_and_uncertainty_only_change_world(monkeypatch):
    base = np.stack([generate_demand("empirical", 90, s) for s in range(1500)]).mean()
    monkeypatch.setenv("EMPIRICAL_WORLD_SCALE", "1.2")
    up = np.stack([generate_demand("empirical", 90, s) for s in range(1500)]).mean()
    assert 1.15 < up / base < 1.25
    assert ed.belief_rate(3) == ed.belief_means()[3]       # belief unchanged by world scale
    monkeypatch.delenv("EMPIRICAL_WORLD_SCALE")
    monkeypatch.setenv("EMPIRICAL_PARAM_UNCERTAINTY", "1")
    a = generate_demand("empirical", 90, 11); b = generate_demand("empirical", 90, 11)
    assert np.array_equal(a, b)


def test_pmf_normalised_and_matches_rate():
    pmf = make_pmf_fn("empirical")
    for t in range(9):
        p = pmf(t)
        assert abs(p.sum() - 1) < 1e-12
        assert abs((p * np.arange(len(p))).sum() - ed.belief_rate(t)) < 0.05


def test_exact_value_matches_simulation():
    params = {"S": 19, "taper_start": 80, "taper_slope": 2.0}
    exact = evaluate_policy_exact("empirical", time_aware_fn("empirical", params))
    pol = TimeAwareBaseStock("empirical", params)
    r = np.array([run_episode(pol, "empirical", s)["reward"] for s in range(5000, 5400)])
    assert abs(r.mean() - exact) < 4 * r.std(ddof=1) / np.sqrt(len(r))


def test_fast_sim_matches_environment():
    seeds = range(5000, 5010)
    d = np.stack([generate_demand("empirical", 90, s) for s in seeds])
    params = {"S": 19, "taper_start": 80, "taper_slope": 2.0}
    fast = fast_sim.simulate(d, fast_sim.time_aware_order_fn("empirical", params))[1]
    real = [run_episode(TimeAwareBaseStock("empirical", params), "empirical", s)["reward"]
            for s in seeds]
    assert np.allclose(fast, real)


def test_observation_has_no_future_information():
    d1 = generate_demand("empirical", 90, 3); d2 = d1.copy(); d2[40:] += 5
    e1, e2 = InventoryEnv("empirical"), InventoryEnv("empirical")
    o1, _ = e1.reset(options={"fixed_demands": d1}); o2, _ = e2.reset(options={"fixed_demands": d2})
    for t in range(40):
        assert np.allclose(o1, o2)
        o1, *_ = e1.step(20); o2, *_ = e2.step(20)


def test_rf_features_do_not_use_future_demand():
    d1 = generate_demand("empirical", 90, 4); d2 = d1.copy(); d2[50:] += 9
    X1, _ = episode_examples(d1, 7); X2, _ = episode_examples(d2, 7)
    assert np.allclose(np.array(X1)[:51], np.array(X2)[:51])


def test_replay_windows_valid():
    import json
    w = json.loads(ed.params_path().read_text())["replay_windows_test"]["windows"]
    assert len(w) > 5 and all(len(x) == 90 and min(x) >= 0 for x in w)
