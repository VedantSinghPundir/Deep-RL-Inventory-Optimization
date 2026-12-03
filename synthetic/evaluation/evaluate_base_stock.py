
import numpy as np

from environment.inventory_env import InventoryEnv
from baselines.base_stock import base_stock_policy


def evaluate_policy(B, seeds):
    results = []

    for seed in seeds:
        env = InventoryEnv()
        env.reset(seed=seed)

        total_reward = 0.0
        total_profit = 0.0
        total_demand = 0
        total_sales = 0
        stockout_days = 0
        total_ending_inventory = 0

        for day in range(env.horizon):
            action = base_stock_policy(
                inventory=env.inventory,
                pending_order=env.pending_order,
                B=B
            )

            obs, reward, terminated, truncated, info = env.step(action)

            sales = info["sales"]
            demand = info["demand"]
            unmet = info["unmet"]
            ending_inventory = info["end_inventory"]
            executed_order = info["executed_order"]

            daily_profit = (
                env.selling_price * sales
                - env.order_cost * executed_order
                - env.holding_cost * ending_inventory
            )

            total_reward += reward
            total_profit += daily_profit
            total_demand += demand
            total_sales += sales
            stockout_days += int(unmet > 0)
            total_ending_inventory += ending_inventory

            if terminated or truncated:
                break

        assert day + 1 == env.horizon

        results.append({
            "reward": total_reward,
            "profit": total_profit,
            "fill_rate": total_sales / total_demand if total_demand else 1.0,
            "stockout_frequency": stockout_days / env.horizon,
            "avg_inventory": total_ending_inventory / env.horizon,
        })

    return {
        metric: np.mean([r[metric] for r in results])
        for metric in results[0]
    }


if __name__ == "__main__":
    # targets = [20, 30, 40, 50, 60, 70, 80]
    targets = list(range(60, 81, 2))

    # Development seeds, not held-out test seeds
    # seeds = range(100, 130)
    seeds = range(1000, 1100)

    print(
        f"{'B':>4} {'Reward':>12} {'Profit':>12} "
        f"{'Fill Rate':>12} {'Stockouts':>12} {'Avg Inv':>10}"
    )

    for B in targets:
        metrics = evaluate_policy(B, seeds)

        print(
            f"{B:>4} "
            f"{metrics['reward']:>12.2f} "
            f"{metrics['profit']:>12.2f} "
            f"{metrics['fill_rate']:>12.3f} "
            f"{metrics['stockout_frequency']:>12.3f} "
            f"{metrics['avg_inventory']:>10.2f}"
        )
