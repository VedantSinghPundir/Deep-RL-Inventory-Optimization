import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from baselines.base_stock import base_stock_policy
from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from evaluation.evaluate_policies import run_episode
from evaluation.metrics import EpisodeAccumulator
from evaluation.policies import ConstantOrder, StaticBaseStock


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
    pol = StaticBaseStock(72)
    got = run_episode(pol, "stationary", 3200)["reward"]
    env = InventoryEnv()
    env.reset(seed=3200)
    total = 0.0
    for _ in range(cfg.HORIZON):
        _, r, *_ = env.step(base_stock_policy(env.inventory, env.pending_order, 72))
        total += r
    assert abs(got - total) < 1e-9
    assert abs(run_episode(ConstantOrder(20), "stationary", 3200)["reward"]
               - run_episode(ConstantOrder(20), "stationary", 3200)["reward"]) < 1e-12


def test_known_unit_test_value_still_holds():
    # Report: fixed order of 20 on seed 42 gives 16,684.50 (reproduced by the audit).
    assert abs(run_episode(ConstantOrder(20), "stationary", 42)["reward"] - 16684.50) < 1e-6


def test_final_seeds_are_refused_without_final_flag():
    with tempfile.TemporaryDirectory() as d:
        cmd = [sys.executable, "-m", "evaluation.evaluate_policies", "--scenario", "stationary",
               "--seeds", "final_test", "--baselines", "always20", "--out", str(Path(d) / "x.csv")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode != 0
        assert "final-test seeds" in (r.stderr + r.stdout)


def test_dev_evaluation_cli_runs_end_to_end():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "dev.csv"
        cmd = [sys.executable, "-m", "evaluation.evaluate_policies", "--scenario", "stationary",
               "--seeds", "5000-5004", "--baselines", "always20", "--out", str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        rows = out.read_text().strip().splitlines()
        assert len(rows) == 6
        meta = json.loads(Path(str(out) + ".meta.json").read_text())
        assert "config_hash" in meta and "packages" in meta


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
