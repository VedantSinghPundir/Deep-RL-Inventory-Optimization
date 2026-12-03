"""
Observation masks for the Stage 6 ablations.

Observation layout (environment/inventory_env.py):
  0 inventory   1 pending order   2..8 seven demand lags   9 time fraction
  10 sin(2 pi day/30)   11 cos(2 pi day/30)

A masked feature is set to 0, so network sizes and checkpoints stay compatible.
"""

import gymnasium as gym
import numpy as np

LAG_IDX = list(range(2, 9))
TIME_IDX = [9, 10, 11]

MASKS = {
    "none": [],
    "no_lags": LAG_IDX,
    "no_time": TIME_IDX,
    "no_lags_no_time": LAG_IDX + TIME_IDX,
}


def apply_mask(obs, ablation):
    idx = MASKS[ablation]
    if not idx:
        return obs
    obs = np.array(obs, copy=True)
    obs[..., idx] = 0.0
    return obs


class MaskObservation(gym.ObservationWrapper):
    def __init__(self, env, ablation):
        super().__init__(env)
        self.ablation = ablation

    def observation(self, obs):
        return apply_mask(obs, self.ablation)
