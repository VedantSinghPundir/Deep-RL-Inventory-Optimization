
import numpy as np

from environment.demand_generator import generate_demand


scenarios = [
    "stationary",
    "overdispersed",
    "seasonal_shock"
]

for scenario in scenarios:
    demands_1 = generate_demand(
        scenario=scenario,
        horizon=90,
        seed=42
    )

    demands_2 = generate_demand(
        scenario=scenario,
        horizon=90,
        seed=42
    )

    # Validate output shape
    assert demands_1.shape == (90,)

    # Demand must be nonnegative integer values
    assert np.issubdtype(demands_1.dtype, np.integer)
    assert np.all(demands_1 >= 0)

    # Same seed must reproduce the same sequence
    assert np.array_equal(demands_1, demands_2)

    print(f"\nScenario: {scenario}")
    print("First 10 demands:", demands_1[:10])
    print(f"Mean demand: {np.mean(demands_1):.2f}")
    print(f"Demand variance: {np.var(demands_1):.2f}")

print("\nALL DEMAND GENERATOR TESTS PASSED")
