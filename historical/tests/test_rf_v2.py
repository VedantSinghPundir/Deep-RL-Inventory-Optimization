import numpy as np
from sklearn.ensemble import RandomForestRegressor

from baselines.rf_v2 import FEATURE_NAMES, build_dataset, episode_examples, make_features, rf_v2_order
from configs import experiment as cfg
from environment.demand_generator import generate_demand
from environment.inventory_env import InventoryEnv
from evaluation.fast_sim import rf_v2_forecasts


def test_features_match_environment_state_every_day():
    for scenario in cfg.SCENARIOS:
        env = InventoryEnv(demand_scenario=scenario)
        env.reset(seed=123)
        X, _ = episode_examples(env.episode_demands)
        for t in range(cfg.HORIZON):
            assert env.day == t
            np.testing.assert_allclose(make_features(env.demand_history, env.day), X[t], rtol=1e-6)
            env.step(20)


def test_target_is_three_day_window_truncated_at_horizon():
    d = generate_demand("stationary", cfg.HORIZON, 5)
    _, y = episode_examples(d)
    assert y[0] == d[0] + d[1] + d[2]
    assert y[10] == d[10:13].sum()
    assert y[88] == d[88] + d[89]
    assert y[89] == d[89]


def test_first_days_use_zero_padded_history_like_the_environment():
    d = generate_demand("stationary", cfg.HORIZON, 5)
    X, _ = episode_examples(d)
    assert list(X[0][:7]) == [0] * 7
    assert X[3][0] == d[2] and X[3][3] == 0


def test_batched_forecasts_equal_stepwise_policy():
    X, y = build_dataset("seasonal_shock", range(8000, 8030))
    rf = RandomForestRegressor(n_estimators=10, max_depth=6, random_state=0).fit(X, y)
    env = InventoryEnv(demand_scenario="seasonal_shock")
    env.reset(seed=77)
    batch = rf_v2_forecasts(rf, env.episode_demands[None, :])[0]
    S = 9
    for t in range(cfg.HORIZON):
        stepwise = rf_v2_order(rf, S, env.day, env.demand_history, env.inventory, env.pending_order)
        target = int(np.ceil(batch[t] + S))
        batched = int(np.clip(target - (env.inventory + env.pending_order), 0, cfg.MAX_ORDER))
        assert stepwise == batched
        env.step(stepwise)


def test_feature_names_length():
    assert len(FEATURE_NAMES) == 10


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
