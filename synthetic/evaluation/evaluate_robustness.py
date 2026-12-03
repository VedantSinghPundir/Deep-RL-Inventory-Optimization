
import numpy as np
import joblib

from stable_baselines3 import DQN, PPO

from environment.inventory_env import InventoryEnv
from environment.demand_generator import generate_demand
from baselines.base_stock import base_stock_policy
from baselines.rf_policy import rf_inventory_policy


SCENARIOS = [
    "stationary",
    "overdispersed",
    "seasonal_shock"
]

SEEDS = range(3200, 3300)

dqn = DQN.load("models/dqn_v2.zip", device="cpu")
ppo = PPO.load("models/ppo_v2_best.zip", device="cpu")
rf = joblib.load("models/rf_stationary.joblib")

POLICIES = ["base_stock", "random_forest", "dqn", "ppo"]


def select_action(policy, obs, env):

    if policy == "base_stock":
        return base_stock_policy(
            env.inventory,
            env.pending_order,
            B=72
        )

    if policy == "random_forest":
        # Observation stores the 7 recent demands,
        # newest first, scaled by 40.
        demand_history = (
            obs[2:9].astype(np.float64) * 40
        ).tolist()

        return rf_inventory_policy(
            model=rf,
            demand_history=demand_history,
            inventory=env.inventory,
            pending_order=env.pending_order,
            safety_stock=12
        )

    if policy == "dqn":
        action, _ = dqn.predict(
            obs, deterministic=True
        )
        return int(action)

    if policy == "ppo":
        action, _ = ppo.predict(
            obs, deterministic=True
        )
        return int(action)

    raise ValueError(f"Unknown policy: {policy}")


def run_episode(policy, scenario, seed):

    # Generate the demand path ONCE.
    fixed_demands = generate_demand(
        scenario=scenario,
        horizon=90,
        seed=seed
    )

    env = InventoryEnv(demand_scenario=scenario)

    obs, _ = env.reset(
        seed=seed,
        options={"fixed_demands": fixed_demands}
    )

    total_reward = 0.0
    total_profit = 0.0
    total_sales = 0
    total_demand = 0
    stockout_days = 0
    inventory_sum = 0.0

    for _ in range(90):

        action = select_action(policy, obs, env)

        obs, reward, terminated, truncated, info = (
            env.step(action)
        )

        total_reward += reward

        total_profit += (
            env.selling_price * info["sales"]
            - env.order_cost * info["executed_order"]
            - env.holding_cost * info["end_inventory"]
        )

        total_sales += info["sales"]
        total_demand += info["demand"]
        stockout_days += int(info["unmet"] > 0)
        inventory_sum += info["end_inventory"]

        if terminated or truncated:
            break

    result = {
        "reward": total_reward,
        "profit": total_profit,
        "fill_rate": (
            total_sales / total_demand
            if total_demand else 1.0
        ),
        "stockouts": stockout_days / 90,
        "avg_inventory": inventory_sum / 90
    }

    env.close()
    return result


def main():

    for scenario in SCENARIOS:

        print(f"\n{'=' * 65}")
        print(f"SCENARIO: {scenario.upper()}")
        print(f"{'=' * 65}")

        results = {}

        for policy in POLICIES:
            results[policy] = [
                run_episode(policy, scenario, seed)
                for seed in SEEDS
            ]

        print(
            f"{'Policy':<16} "
            f"{'Reward':>10} "
            f"{'Profit':>10} "
            f"{'Fill':>8} "
            f"{'Stockouts':>10} "
            f"{'AvgInv':>9}"
        )

        for policy in POLICIES:

            means = {
                metric: np.mean([
                    r[metric]
                    for r in results[policy]
                ])
                for metric in [
                    "reward", "profit", "fill_rate",
                    "stockouts", "avg_inventory"
                ]
            }

            print(
                f"{policy:<16} "
                f"{means['reward']:>10.2f} "
                f"{means['profit']:>10.2f} "
                f"{means['fill_rate']:>8.3f} "
                f"{means['stockouts']:>10.3f} "
                f"{means['avg_inventory']:>9.2f}"
            )

        # Paired reward difference relative to base-stock.
        base_rewards = np.array([
            r["reward"]
            for r in results["base_stock"]
        ])

        print("\nPaired reward difference vs base-stock:")

        for policy in POLICIES[1:]:

            other_rewards = np.array([
                r["reward"]
                for r in results[policy]
            ])

            differences = other_rewards - base_rewards

            mean_diff = differences.mean()

            # Normal-approximation CI for the
            # mean of the paired differences.
            se = differences.std(ddof=1) / np.sqrt(
                len(differences)
            )

            lower = mean_diff - 1.96 * se
            upper = mean_diff + 1.96 * se

            print(
                f"{policy:<16} "
                f"Diff={mean_diff:>9.2f} "
                f"95% CI=[{lower:.2f}, {upper:.2f}]"
            )


if __name__ == "__main__":
    main()
