"""
Checkpoint-selection callback.

* Evaluates on the unscaled environment using the CHECKPOINT-SELECTION seeds
  (5000-5099), never the final-test seeds.
* Runs at the START of a rollout (`_on_rollout_start`), i.e. after the previous
  gradient updates have been applied -- this fixes the earlier timing artefact where
  the logged score lagged the saved weights by one update.
* Selection rule (written down in PREREG): keep the checkpoint with the highest mean
  reward on the selection seeds; ties go to the later checkpoint. The end-of-training
  model is a candidate too (evaluate_and_maybe_save is called once more after learn()).
* Saves the VecNormalize statistics next to every saved model.
"""

import csv
from pathlib import Path

import numpy as np
from stable_baselines3.common.callbacks import BaseCallback

from evaluation.sb3_eval import identity, rollout_batch, summarize


class SelectionEvalCallback(BaseCallback):
    def __init__(self, scenario, eval_seeds, eval_freq, out_dir, ablation="none", verbose=0):
        super().__init__(verbose)
        self.scenario = scenario
        self.eval_seeds = list(eval_seeds)
        self.eval_freq = eval_freq
        self.out_dir = Path(out_dir)
        self.ablation = ablation
        self.best_reward = -np.inf
        self.best_timesteps = None
        self.history = []
        self._last_eval = 0

    def _normalizer(self):
        vn = self.model.get_vec_normalize_env()
        return vn.normalize_obs if vn is not None else identity

    def evaluate_and_maybe_save(self, timesteps=None):
        timesteps = self.num_timesteps if timesteps is None else timesteps
        results = rollout_batch(
            self.model, self._normalizer(), self.scenario, self.eval_seeds, self.ablation
        )
        s = summarize(results)
        improved = s["mean_reward"] >= self.best_reward   # ties -> later checkpoint
        if improved:
            self.best_reward = s["mean_reward"]
            self.best_timesteps = timesteps
            self.model.save(self.out_dir / "best_model")
            vn = self.model.get_vec_normalize_env()
            if vn is not None:
                vn.save(str(self.out_dir / "best_vecnormalize.pkl"))
        self.history.append({
            "timesteps": timesteps,
            "mean_reward": s["mean_reward"],
            "mean_fill_rate": s["mean_fill_rate"],
            "is_best_so_far": int(improved),
        })
        if self.verbose:
            print(f"[eval] steps={timesteps} reward={s['mean_reward']:.1f} "
                  f"fill={s['mean_fill_rate']:.3f}{' *' if improved else ''}", flush=True)
        return s

    def _on_rollout_start(self) -> None:
        if self.num_timesteps - self._last_eval >= self.eval_freq:
            self._last_eval = self.num_timesteps
            self.evaluate_and_maybe_save()

    def _on_step(self) -> bool:
        return True

    def write_history(self, path):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(
                f, fieldnames=["timesteps", "mean_reward", "mean_fill_rate", "is_best_so_far"]
            )
            w.writeheader()
            w.writerows(self.history)
