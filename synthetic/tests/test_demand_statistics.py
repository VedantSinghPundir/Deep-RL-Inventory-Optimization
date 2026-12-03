
import numpy as np

from environment.demand_generator import generate_demand


N_EPISODES = 1000
HORIZON = 90


def sample_episodes(scenario):
    return np.array([
        generate_demand(
            scenario=scenario,
            horizon=HORIZON,
            seed=seed
        )
        for seed in range(N_EPISODES)
    ])


# 1. Stationary Poisson demand
stationary = sample_episodes("stationary")

stationary_mean = stationary.mean()
stationary_variance = stationary.var()

print("\nSTATIONARY POISSON")
print(f"Expected mean: 20 | Observed: {stationary_mean:.3f}")
print(f"Expected variance: 20 | Observed: {stationary_variance:.3f}")

assert abs(stationary_mean - 20) < 0.5
assert abs(stationary_variance - 20) < 2.0

print("STATIONARY STATISTICAL TEST PASSED")


# 2. Overdispersed Negative Binomial demand
overdispersed = sample_episodes("overdispersed")

overdispersed_mean = overdispersed.mean()
overdispersed_variance = overdispersed.var()

print("\nOVERDISPERSED NEGATIVE BINOMIAL")
print(f"Expected mean: 20 | Observed: {overdispersed_mean:.3f}")
print(f"Expected variance: 60 | Observed: {overdispersed_variance:.3f}")

assert abs(overdispersed_mean - 20) < 0.5
assert abs(overdispersed_variance - 60) < 4.0

print("OVERDISPERSED STATISTICAL TEST PASSED")


# 3. Seasonal + shock demand
seasonal = sample_episodes("seasonal_shock")

# Three complete 30-day cycles have zero mean
# sinusoidal contribution. A 12-unit shock lasting
# five days adds 60 expected units per episode.
expected_episode_mean = 20 + (12 * 5 / HORIZON)

observed_mean = seasonal.mean()

print("\nSEASONAL + SHOCK")
print(f"Expected overall mean: {expected_episode_mean:.3f}")
print(f"Observed overall mean: {observed_mean:.3f}")

assert abs(observed_mean - expected_episode_mean) < 0.6

# Days 0-14 cannot contain a shock, so we can
# independently validate the seasonal component.
days = np.arange(15)

expected_rates = 20 + 6 * np.sin(
    2 * np.pi * days / 30
)

observed_rates = seasonal[:, :15].mean(axis=0)

rmse = np.sqrt(
    np.mean((observed_rates - expected_rates) ** 2)
)

print(f"First 15-day seasonal-rate RMSE: {rmse:.3f}")

assert rmse < 1.0

print("SEASONAL STATISTICAL TEST PASSED")

print("\nALL STATISTICAL DEMAND TESTS PASSED")
