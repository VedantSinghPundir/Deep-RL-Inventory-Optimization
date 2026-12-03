
import joblib
import numpy as np

from environment.inventory_env import InventoryEnv
from baselines.rf_policy import rf_inventory_policy


def evaluate_rf(model, safety_stock, seeds):
    results = []

    for seed in seeds:
        env = InventoryEnv()
        env.reset(seed=seed)

        total_reward = 0.0
        total_profit = 0.0
        total_demand = 0
        total_sales = 0
        stockout_days = 0
        total_inventory = 0

        for day in range(env.horizon):
            action = rf_inventory_policy(
                model=model,
                demand_history=env.demand_history,
                inventory=env.inventory,
                pending_order=env.pending_order,
                safety_stock=safety_stock
            )

            obs, reward, terminated, truncated, info = env.step(action)

            sales = info["sales"]
            demand = info["demand"]
            unmet = info["unmet"]
            end_inventory = info["end_inventory"]
            executed_order = info["executed_order"]

            daily_profit = (
                env.selling_price * sales
                - env.order_cost * executed_order
                - env.holding_cost * end_inventory
            )

            total_reward += reward
            total_profit += daily_profit
            total_sales += sales
            total_demand += demand
            stockout_days += int(unmet > 0)
            total_inventory += end_inventory

            if terminated or truncated:
                break

        assert day + 1 == env.horizon

        results.append({
            "reward": total_reward,
            "profit": total_profit,
            "fill_rate": total_sales / total_demand if total_demand else 1.0,
            "stockouts": stockout_days / env.horizon,
            "avg_inventory": total_inventory / env.horizon
        })

    return {
        metric: np.mean([r[metric] for r in results])
        for metric in results[0]
    }


if __name__ == "__main__":
    model = joblib.load("models/rf_stationary.joblib")

    safety_stocks = [0, 4, 8, 12, 16, 20, 24]
    validation_seeds = range(1000, 1100)

    print(
        f"{'Safety':>8} {'Reward':>12} {'Profit':>12} "
        f"{'Fill Rate':>10} {'Stockouts':>10} {'Avg Inv':>10}"
    )

    for safety in safety_stocks:
        metrics = evaluate_rf(
            model=model,
            safety_stock=safety,
            seeds=validation_seeds
        )

        print(
            f"{safety:>8} "
            f"{metrics['reward']:>12.2f} "
            f"{metrics['profit']:>12.2f} "
            f"{metrics['fill_rate']:>10.3f} "
            f"{metrics['stockouts']:>10.3f} "
            f"{metrics['avg_inventory']:>10.2f}"
        )