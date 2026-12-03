
import joblib
import numpy as np

from environment.inventory_env import InventoryEnv
from baselines.base_stock import base_stock_policy
from baselines.rf_policy import rf_inventory_policy


def evaluate_episode(seed, policy_name, model=None):
    env = InventoryEnv()
    env.reset(seed=seed)

    reward_total = 0.0
    profit_total = 0.0
    demand_total = 0
    sales_total = 0
    stockout_days = 0
    inventory_total = 0.0

    for _ in range(env.horizon):
        if policy_name == "base_stock":
            action = base_stock_policy(
                env.inventory,
                env.pending_order,
                B=72
            )
        elif policy_name == "random_forest":
            action = rf_inventory_policy(
                model=model,
                demand_history=env.demand_history,
                inventory=env.inventory,
                pending_order=env.pending_order,
                safety_stock=12
            )
        else:
            raise ValueError("Unknown policy")

        _, reward, terminated, truncated, info = env.step(action)

        reward_total += reward
        profit_total += (
            env.selling_price * info["sales"]
            - env.order_cost * info["executed_order"]
            - env.holding_cost * info["end_inventory"]
        )

        demand_total += info["demand"]
        sales_total += info["sales"]
        stockout_days += int(info["unmet"] > 0)
        inventory_total += info["end_inventory"]

        if terminated or truncated:
            break

    return {
        "reward": reward_total,
        "profit": profit_total,
        "fill_rate": sales_total / demand_total if demand_total else 1.0,
        "stockouts": stockout_days / env.horizon,
        "avg_inventory": inventory_total / env.horizon,
    }


if __name__ == "__main__":
    model = joblib.load("models/rf_stationary.joblib")

    seeds = range(2000, 2200)

    base_results = [
        evaluate_episode(seed, "base_stock")
        for seed in seeds
    ]

    rf_results = [
        evaluate_episode(seed, "random_forest", model)
        for seed in seeds
    ]

    print(f"{'Metric':<20} {'Base-stock':>14} {'Random Forest':>16}")

    for metric in base_results[0]:
        base_mean = np.mean([r[metric] for r in base_results])
        rf_mean = np.mean([r[metric] for r in rf_results])

        print(f"{metric:<20} {base_mean:>14.4f} {rf_mean:>16.4f}")

    # Paired reward differences: RF minus base-stock
    differences = np.array([
        rf["reward"] - base["reward"]
        for base, rf in zip(base_results, rf_results)
    ])

    mean_diff = np.mean(differences)
    se = np.std(differences, ddof=1) / np.sqrt(len(differences))

    # Approximate 95% CI for 200 paired episodes
    ci = (mean_diff - 1.972 * se, mean_diff + 1.972 * se)

    print(f"\nMean paired reward difference (RF - Base): {mean_diff:.2f}")
    print(f"Approximate 95% CI: [{ci[0]:.2f}, {ci[1]:.2f}]")
    print(f"RF wins: {np.mean(differences > 0):.1%}")
