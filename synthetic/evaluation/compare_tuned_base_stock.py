
import numpy as np

from environment.inventory_env import InventoryEnv
from environment.demand_generator import generate_demand
from baselines.base_stock import base_stock_policy
from evaluation.evaluate_robustness import run_episode


BEST_B = {
    "stationary": 72,
    "overdispersed": 82,
    "seasonal_shock": 86
}

SEEDS = range(3200, 3300)


def evaluate_tuned_base_stock(scenario, seed, B):
    demands = generate_demand(
        scenario=scenario,
        horizon=90,
        seed=seed
    )

    env = InventoryEnv(demand_scenario=scenario)

    obs, _ = env.reset(
        seed=seed,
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
    for scenario, B in BEST_B.items():

        base_rewards = np.array([
            evaluate_tuned_base_stock(scenario, seed, B)
            for seed in SEEDS
        ])

        ppo_rewards = np.array([
            run_episode("ppo", scenario, seed)["reward"]
            for seed in SEEDS
        ])

        differences = ppo_rewards - base_rewards

        mean_diff = differences.mean()
        se = differences.std(ddof=1) / np.sqrt(len(differences))

        lower = mean_diff - 1.96 * se
        upper = mean_diff + 1.96 * se

        print(f"\nSCENARIO: {scenario}")
        print(f"Tuned B: {B}")
        print(f"Tuned base-stock: {base_rewards.mean():.2f}")
        print(f"Frozen PPO:       {ppo_rewards.mean():.2f}")
        print(f"PPO - Base:       {mean_diff:+.2f}")
        print(f"95% CI: [{lower:.2f}, {upper:.2f}]")


if __name__ == "__main__":
    main()
