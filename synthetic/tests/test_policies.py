import numpy as np
from sklearn.ensemble import RandomForestRegressor

from baselines.rf_policy import rf_inventory_policy
from configs import experiment as cfg
from environment.demand_generator import generate_demand
from environment.inventory_env import InventoryEnv
from evaluation.policies import RFv1


def test_batched_rf_v1_equals_original_policy_step_by_step(tmp_path=None):
    import joblib, tempfile, os
    rng = np.random.default_rng(0)
    X = rng.poisson(20, size=(2000, 7)).astype(np.float32)
    y = rng.poisson(20, size=2000).astype(np.float32)
    rf = RandomForestRegressor(n_estimators=10, max_depth=6, random_state=0).fit(X, y)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "rf.joblib")
        joblib.dump(rf, path)
        pol = RFv1(path, safety_stock=12)
        for scenario in cfg.SCENARIOS:
            env = InventoryEnv(demand_scenario=scenario)
            obs, _ = env.reset(seed=4321)
            pol.begin_episode(env.episode_demands)
            for _ in range(cfg.HORIZON):
                original = rf_inventory_policy(rf, env.demand_history, env.inventory,
                                               env.pending_order, safety_stock=12)
                assert pol.act(obs, env) == original
                obs, *_ = env.step(original)


if __name__ == "__main__":
    test_batched_rf_v1_equals_original_policy_step_by_step()
    print("PASS")
