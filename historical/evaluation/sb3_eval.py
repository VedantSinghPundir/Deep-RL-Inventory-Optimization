"""
Evaluate a Stable-Baselines3 policy on the real, UNSCALED environment.

Used both by the training callback (checkpoint selection) and by the final
evaluation script. Episodes are stepped in lock-step so each day needs only one
batched network call.

If the model was trained with VecNormalize, its saved statistics MUST be applied
at test time; `load_sb3` does this when a vecnormalize file is given.
"""

from pathlib import Path

import numpy as np

from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from environment.obs_masks import apply_mask
from evaluation.metrics import EpisodeAccumulator


def identity(obs):
    return obs


def load_sb3(algo, model_path, vecnorm_path=None, scenario="stationary", device="cpu"):
    from stable_baselines3 import DQN, PPO
    from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

    cls = {"ppo": PPO, "dqn": DQN}[algo]
    model = cls.load(str(model_path), device=device)
    normalize = identity
    if vecnorm_path is not None and Path(vecnorm_path).exists():
        dummy = DummyVecEnv([lambda: InventoryEnv(demand_scenario=scenario)])
        vn = VecNormalize.load(str(vecnorm_path), dummy)
        vn.training = False
        vn.norm_reward = False
        normalize = vn.normalize_obs
    return model, normalize


def rollout_batch(model, normalize, scenario, seeds, ablation="none", demands=None):
    """
    Deterministic rollouts of `model` on demand seeds `seeds`.
    demands: optional list of fixed demand arrays (one per seed), e.g. shock variants.
    Returns one metrics dict per episode (see evaluation/metrics.py).
    """
    seeds = list(seeds)
    envs = [InventoryEnv(demand_scenario=scenario) for _ in seeds]
    obs = []
    for i, (env, s) in enumerate(zip(envs, seeds)):
        options = None if demands is None else {"fixed_demands": demands[i]}
        o, _ = env.reset(seed=int(s), options=options)
        obs.append(o)
    obs = np.stack(obs)
    accs = [EpisodeAccumulator() for _ in seeds]

    for _ in range(cfg.HORIZON):
        batch = normalize(apply_mask(obs, ablation))
        actions, _ = model.predict(batch, deterministic=True)
        next_obs = []
        for i, env in enumerate(envs):
            o, _, terminated, truncated, info = env.step(int(actions[i]))
            accs[i].add(info)
            next_obs.append(o)
        obs = np.stack(next_obs)
    return [a.result() for a in accs]


def summarize(results):
    return {
        "mean_reward": float(np.mean([r["reward"] for r in results])),
        "mean_fill_rate": float(np.mean([r["fill_rate"] for r in results])),
    }
