
import numpy as np

from environment.inventory_env import InventoryEnv
from environment.demand_generator import generate_demand
from baselines.base_stock import base_stock_policy


SCENARIOS = [
    "stationary",
    "overdispersed",
    "seasonal_shock"
]

CANDIDATE_B = range(50, 101, 2)
TUNING_SEEDS = range(3300, 3400)


def evaluate_base_stock(B, demands, scenario):
    env = InventoryEnv(demand_scenario=scenario)

    obs, _ = env.reset(
        options={"fixed_demands": demands}
    )

    total_reward = 0.0

    while True:
        action = base_stock_policy(
            inventory=env.inventory,
            pending_order=env.pending_order,
            B=B
        )

        obs, reward, terminated, truncated, info = (
            env.step(action)
        )

        total_reward += reward

        if terminated or truncated:
            break

    env.close()
    return total_reward


def main():
    for scenario in SCENARIOS:

        # Generate paths once so every candidate
        # B experiences the exact same demand.
        paths = [
            generate_demand(
                scenario=scenario,
                horizon=90,
                seed=seed
            )
            for seed in TUNING_SEEDS
        ]

        scores = []

        for B in CANDIDATE_B:
            rewards = [
                evaluate_base_stock(B, path, scenario)
                for path in paths
            ]

            scores.append((B, np.mean(rewards)))

        best_B, best_reward = max(
            scores,
            key=lambda item: item[1]
        )

        print(f"\nSCENARIO: {scenario}")
        print(f"Best B: {best_B}")
        print(f"Mean tuning reward: {best_reward:.2f}")

        print("Top 5 candidates:")
        for B, score in sorted(
            scores,
            key=lambda item: item[1],
            reverse=True
        )[:5]:
            print(f"  B={B:3d} Reward={score:.2f}")


if __name__ == "__main__":
    main()
