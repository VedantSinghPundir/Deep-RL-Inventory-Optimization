import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from baselines.time_aware_base_stock import time_aware_order
from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from evaluation.evaluate_policies import baseline_cli_name, run_episode
from evaluation.metrics import EpisodeAccumulator
from evaluation.policies import TimeAwareBaseStock


def test_reward_components_sum_to_environment_reward():
    for scenario in cfg.SCENARIOS:
        env = InventoryEnv(demand_scenario=scenario)
        env.reset(seed=31)
        acc, total = EpisodeAccumulator(), 0.0
        rng = np.random.default_rng(0)
        for _ in range(cfg.HORIZON):
            _, r, _, _, info = env.step(int(rng.integers(0, 41)))
            acc.add(info)
            total += r
        res = acc.result()
        assert abs(res["reward"] - total) < 1e-6
        assert abs(res["revenue"] - res["order_cost"] - res["holding_cost"]
                   - res["shortage_cost"] - res["reward"]) < 1e-6


def test_run_episode_matches_direct_loop():
    params = {"S": 13, "taper_start": 80, "taper_slope": 1.0}
    pol = TimeAwareBaseStock("stationary", params)
    got = run_episode(pol, "stationary", 3200)["reward"]
    env = InventoryEnv()
    env.reset(seed=3200)
    total = 0.0
    for _ in range(cfg.HORIZON):
        _, r, *_ = env.step(time_aware_order(
            "stationary", env.day, env.inventory, env.pending_order, params))
        total += r
    assert abs(got - total) < 1e-9


def test_final_seeds_are_refused_without_final_flag():
    with tempfile.TemporaryDirectory() as d:
        cmd = [sys.executable, "-m", "evaluation.evaluate_policies", "--scenario", "stationary",
               "--seeds", "final_test", "--baselines", "time_aware", "--out", str(Path(d) / "x.csv")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode != 0
        assert "final-test seeds" in (r.stderr + r.stdout)


def test_dev_evaluation_cli_runs_end_to_end():
    assert baseline_cli_name("rf_v2") == "rf"
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "dev.csv"
        cmd = [sys.executable, "-m", "evaluation.evaluate_policies", "--scenario", "empirical",
               "--seeds", "5000-5004", "--baselines", "time_aware", "rf", "dp",
               "--tuning-dir", "results/emp/FOODS_3_555__CA_1/baseline_tuning",
               "--dp-dir", "models/emp/FOODS_3_555__CA_1/dp",
               "--out", str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        rows = out.read_text().strip().splitlines()
        assert len(rows) == 16
        meta = json.loads(Path(str(out) + ".meta.json").read_text())
        assert "config_hash" in meta and "packages" in meta


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
