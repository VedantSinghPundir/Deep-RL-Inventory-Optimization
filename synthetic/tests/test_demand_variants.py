import numpy as np

from environment.demand_generator import generate_demand
from environment.demand_variants import seasonal_shock_demand


def test_default_reproduces_original_generator_exactly():
    for seed in list(range(0, 40)) + [3200, 4000, 5000]:
        np.testing.assert_array_equal(
            seasonal_shock_demand(seed), generate_demand("seasonal_shock", 90, seed))


def test_shock_size_and_start_are_respected():
    big = np.mean([seasonal_shock_demand(s, shock_size=60, shock_start=40)[40:45].mean()
                   for s in range(200)])
    none = np.mean([seasonal_shock_demand(s, shock_size=0, shock_start=40)[40:45].mean()
                    for s in range(200)])
    assert big > none + 40


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
