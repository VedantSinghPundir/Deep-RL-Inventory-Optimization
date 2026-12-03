"""
Single source of truth for the experiment protocol.

Everything that must stay fixed across policies (costs, seed ranges, budgets,
hyperparameter search spaces) lives here, so it can be committed, hashed and
cited in the report. Do NOT edit the cost numbers or the final seed range
after results have been seen; see PREREG.md.
"""

import hashlib
import json

# ---------------------------------------------------------------------------
# Environment facts (mirrored from environment/inventory_env.py and checked
# against it in tests/test_config.py -- the environment file stays the source
# of truth for the simulator itself).
# ---------------------------------------------------------------------------
HORIZON = 90
LEAD_TIME = 2
MAX_ORDER = 40
INITIAL_INVENTORY = 40

COSTS = {
    "selling_price": 20.0,   # v: revenue per unit sold
    "order_cost": 10.0,      # c: paid when the order is placed
    "holding_cost": 0.5,     # h: per unit left at end of day
    "shortage_cost": 5.0,    # b: per unit of unmet demand (lost sale)
}

SCENARIOS = ("stationary", "overdispersed", "seasonal_shock")

# --- Extension (branch extension/empirical-demand): 4th scenario, demand fitted to real M5 data ---
EMPIRICAL_SCENARIO = "empirical"
ALL_SCENARIOS = SCENARIOS + (EMPIRICAL_SCENARIO,)


def cycle_period(scenario):
    """Period (days) of the cyclic time features: 30 for the original scenarios, 7 (weekday) for empirical."""
    return 7 if scenario == EMPIRICAL_SCENARIO else SEASONAL_PERIOD

# Order in which RL is trained/evaluated: professor asked for most attention
# and seeds on the seasonal + shock setting.
SCENARIO_PRIORITY = ("seasonal_shock", "overdispersed", "stationary")

# Demand-process facts used by the model-based baselines. They mirror
# environment/demand_generator.py.
POISSON_MEAN = 20.0
NEGBIN_N = 10
NEGBIN_P = 1.0 / 3.0
SEASONAL_BASE = 20.0
SEASONAL_AMPLITUDE = 6.0
SEASONAL_PERIOD = 30
SHOCK_SIZE = 12.0
SHOCK_LENGTH = 5

# ---------------------------------------------------------------------------
# Seed ranges (inclusive). Disjoint by construction.
# ---------------------------------------------------------------------------
SEED_RANGES = {
    # Legacy ranges already used in earlier work -- treat as exploratory/burned.
    "legacy_base_stock_tuning": (1000, 1099),
    "legacy_heldout_baselines": (2000, 2199),
    "legacy_validation": (3000, 3099),
    "legacy_robustness": (3200, 3299),
    "legacy_scenario_tuning": (3300, 3399),
    # New protocol (PREREG.md).
    "final_test": (4000, 4199),          # touched once, after freeze
    "checkpoint_selection": (5000, 5099),  # RL checkpoint + RL hyperparameter selection
    "baseline_tuning": (7000, 7099),     # static B, time-aware params, RF-V2 safety stock
    "rf_train": (8000, 8499),            # RF-V2 training episodes
    "rf_val": (8500, 8599),              # RF-V2 forecast-error check (not used for tuning)
    # Reserved for a re-run if a bug is found after the final test.
    "final_rerun_reserve": (6000, 6199),
    # Extension (empirical scenario only; disjoint from every range above).
    "emp_final_test": (24000, 24199),
}

# RL training environments draw demand seeds from the generator's own random
# stream (2**32 range) after their first episode. Their *first* episode uses
# the training seed itself, so RL training seeds MUST stay below 1000 to
# avoid touching any reserved range above.
MAX_RL_TRAIN_SEED = 999

# ---------------------------------------------------------------------------
# RL protocol
# ---------------------------------------------------------------------------
RL_GAMMA = 0.99          # close to 1 so training objective ~ undiscounted 90-day profit
RL_REWARD_SCALE = 0.01   # training only; all evaluation is in original units
N_ENVS = 8
RL_TRAIN_SEEDS = (0, 1, 2, 3, 4)   # >= 5 training seeds per method and scenario

TUNING_TIMESTEPS = 300_000
FINAL_TIMESTEPS = {"ppo": 1_500_000, "dqn": 1_000_000}
N_TUNING_CONFIGS = 12     # same number for PPO and DQN
TUNING_SAMPLER_SEED = 1234
EVAL_FREQ_TIMESTEPS = 50_000   # checkpoint evaluation cadence

PPO_DEFAULTS = {
    "learning_rate": 3e-4,
    "n_steps": 512,          # per env; rollout = n_steps * N_ENVS
    "batch_size": 256,
    "n_epochs": 10,
    "gae_lambda": 0.95,
    "clip_range": 0.2,
    "ent_coef": 0.01,
    "net_arch": [64, 64],
}
PPO_SPACE = {
    "learning_rate": [1e-4, 3e-4, 1e-3],
    "n_steps": [256, 512, 1024],
    "batch_size": [128, 256, 512],
    "n_epochs": [5, 10],
    "ent_coef": [0.0, 0.003, 0.01],
    "net_arch": [[64, 64], [128, 128], [256, 256]],
}

DQN_DEFAULTS = {
    "learning_rate": 1e-4,
    "buffer_size": 100_000,
    "learning_starts": 10_000,
    "batch_size": 128,
    "train_freq": 4,
    "gradient_steps": 8,
    "target_update_interval": 2000,
    "exploration_fraction": 0.3,
    "exploration_final_eps": 0.05,
    "net_arch": [64, 64],
}
DQN_SPACE = {
    "learning_rate": [1e-4, 3e-4, 1e-3],
    "batch_size": [64, 128, 256],
    "gradient_steps": [4, 8, 16],
    "target_update_interval": [1000, 2000, 5000],
    "exploration_fraction": [0.2, 0.3, 0.5],
    "exploration_final_eps": [0.02, 0.05],
    "net_arch": [[64, 64], [128, 128], [256, 256]],
}

# ---------------------------------------------------------------------------
# Baseline tuning grids (all tuned on SEED_RANGES["baseline_tuning"])
# ---------------------------------------------------------------------------
STATIC_B_GRID = list(range(50, 111, 1))
TIME_AWARE_S_GRID = list(range(0, 31, 1))
TIME_AWARE_TAPER_START_GRID = [90, 80, 70, 60]   # 90 = no taper
TIME_AWARE_TAPER_SLOPE_GRID = [1.0, 2.0, 4.0]
RF_SAFETY_GRID = list(range(0, 31, 1))
RF_N_TRAIN_EPISODES = 500
RF_PARAMS = {
    "n_estimators": 200,
    "max_depth": 12,
    "min_samples_leaf": 5,
    "random_state": 42,
}

# Pre-declared decision thresholds (see PREREG addendum).
GATE1_DP_GAP_TIE = 0.005       # DP optimum within 0.5% of base-stock -> tie setting
GATE2_RL_STATIONARY_WITHIN = 0.01   # RL should come within 1% of base-stock / DP
DEBUG_TRIGGER_GAP = 0.02       # >2% below base-stock after a fair budget -> debug first


def seed_range(name):
    """Inclusive (lo, hi) pair -> python range."""
    lo, hi = SEED_RANGES[name]
    return range(lo, hi + 1)


def config_hash():
    """Stable hash of every setting above, stored with every result file."""
    payload = {
        k: v for k, v in globals().items()
        if k.isupper() and isinstance(v, (int, float, str, tuple, list, dict))
    }
    blob = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:12]
