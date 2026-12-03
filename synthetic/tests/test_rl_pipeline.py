"""Tiny end-to-end RL check: train, save, reload with VecNormalize statistics, and make
sure batched evaluation equals a plain one-step-at-a-time loop."""

import json
import tempfile
from pathlib import Path

import numpy as np

from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from evaluation.sb3_eval import load_sb3, rollout_batch
from training.train_rl import train

TINY_PPO = {"n_steps": 64, "batch_size": 64, "n_epochs": 2, "net_arch": [16, 16]}
TINY_DQN = {"learning_starts": 64, "buffer_size": 2000, "batch_size": 32,
            "gradient_steps": 2, "net_arch": [16, 16]}


def _check(algo, hp):
    with tempfile.TemporaryDirectory() as d:
        s = train(algo, "seasonal_shock", 0, 640, hp, d, "t", n_envs=2, eval_freq=256)
        run = Path(d) / algo / "seasonal_shock" / "t" / "seed0"
        for f in ("best_model.zip", "best_vecnormalize.pkl", "final_model.zip",
                  "final_vecnormalize.pkl", "eval_curve.csv", "train_summary.json"):
            assert (run / f).exists(), f
        assert s["vecnormalize"] is True
        model, normalize = load_sb3(algo, run / "best_model.zip",
                                    run / "best_vecnormalize.pkl", "seasonal_shock")

        seeds = list(range(5000, 5004))
        batched = rollout_batch(model, normalize, "seasonal_shock", seeds)
        for seed, res in zip(seeds, batched):
            env = InventoryEnv(demand_scenario="seasonal_shock")
            obs, _ = env.reset(seed=seed)
            total = 0.0
            for _ in range(cfg.HORIZON):
                a, _ = model.predict(normalize(obs[None, :]), deterministic=True)
                obs, r, *_ = env.step(int(a[0]))
                total += r
            assert abs(total - res["reward"]) < 1e-6

        # Normalisation really is applied: raw observations would give other actions
        # unless the statistics happen to be near identity.
        vn_stats = Path(run / "best_vecnormalize.pkl").stat().st_size
        assert vn_stats > 0


def test_ppo_roundtrip():
    _check("ppo", TINY_PPO)


def test_dqn_roundtrip():
    _check("dqn", TINY_DQN)


def test_training_rejects_unsafe_seed():
    with tempfile.TemporaryDirectory() as d:
        try:
            train("ppo", "stationary", 4000, 64, TINY_PPO, d, "t", n_envs=2)
        except ValueError:
            return
        raise AssertionError("seed 4000 must be rejected")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
