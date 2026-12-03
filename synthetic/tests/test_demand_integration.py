
import numpy as np
import pytest

from environment.inventory_env import InventoryEnv
from environment.demand_generator import generate_demand


@pytest.mark.parametrize("scenario", [
    "stationary",
    "overdispersed",
    "seasonal_shock",
])
def test_scenario(scenario):
    env = InventoryEnv(demand_scenario=scenario)

    obs, info = env.reset(seed=42)

    expected_demands = generate_demand(
        scenario=scenario,
        horizon=90,
        seed=42
    )

    assert obs.shape == (12,)
    assert env.observation_space.contains(obs)

    observed_demands = []

    for day in range(90):
        obs, reward, terminated, truncated, info = env.step(20)

        observed_demands.append(info["demand"])

        assert np.isfinite(reward)
        assert env.observation_space.contains(obs)

        if day < 89:
            assert not terminated
        else:
            assert terminated
            assert not truncated

    assert np.array_equal(
        observed_demands,
        expected_demands
    )

    env.close()
    print(f"{scenario}: INTEGRATION TEST PASSED")

# Verify predetermined demand overrides the scenario
fixed = [0] * 90
env = InventoryEnv(demand_scenario="seasonal_shock")

env.reset(
    seed=42,
    options={"fixed_demands": fixed}
)

_, _, _, _, info = env.step(0)
assert info["demand"] == 0

env.close()
print("FIXED DEMAND OVERRIDE TEST PASSED")
