
import numpy as np

from environment.inventory_env import InventoryEnv
from baselines.base_stock import base_stock_policy


def episode_reward(B, seed):
    env = InventoryEnv()
    env.reset(seed=seed)

    total = 0.0

    for _ in range(env.horizon):
        action = base_stock_policy(
            env.inventory,
            env.pending_order,
            B
        )

        _, reward, terminated, truncated, _ = env.step(action)
        total += reward

        if terminated or truncated:
            break

    return total


seeds = range(1000, 1100)

rewards_70 = np.array([
    episode_reward(70, seed) for seed in seeds
])

rewards_72 = np.array([
    episode_reward(72, seed) for seed in seeds
])

differences = rewards_72 - rewards_70

mean_difference = np.mean(differences)

standard_error = (
    np.std(differences, ddof=1) / np.sqrt(len(differences))
)

# Approximate 95% confidence interval
ci_lower = mean_difference - 1.984 * standard_error
ci_upper = mean_difference + 1.984 * standard_error

print(f"Mean paired difference (72 - 70): {mean_difference:.2f}")
print(f"Approximate 95% CI: [{ci_lower:.2f}, {ci_upper:.2f}]")
print(f"Fraction of episodes B=72 wins: {np.mean(differences > 0):.2%}")