
import numpy as np
from stable_baselines3 import PPO

from environment.inventory_env import InventoryEnv
from baselines.base_stock import base_stock_policy


model = PPO.load("models/ppo_v2_final.zip", device="cpu")


def evaluate_episode(seed, policy):
    env = InventoryEnv()
    obs, _ = env.reset(seed=seed)

    total_reward = 0.0
    total_profit = 0.0
    total_demand = 0
    total_sales = 0
    stockout_days = 0
    total_inventory = 0
    actions = []

    while True:
        if policy == "ppo":
            action, _ = model.predict(
                obs,
                deterministic=True
            )
            action = int(action)

        elif policy == "base":
            action = base_stock_policy(
                env.inventory,
                env.pending_order,
                B=72
            )
        else:
            raise ValueError("Unknown policy")

        actions.append(action)

        obs, reward, terminated, truncated, info = env.step(action)

        total_reward += reward

        total_profit += (
            env.selling_price * info["sales"]
            - env.order_cost * info["executed_order"]
            - env.holding_cost * info["end_inventory"]
        )

        total_demand += info["demand"]
        total_sales += info["sales"]
        stockout_days += int(info["unmet"] > 0)
        total_inventory += info["end_inventory"]

        if terminated or truncated:
            break

    result = {
        "reward": total_reward,
        "profit": total_profit,
        "fill_rate": (
            total_sales / total_demand
            if total_demand > 0 else 1.0
        ),
        "stockouts": stockout_days / env.horizon,
        "avg_inventory": total_inventory / env.horizon,
        "actions": actions
    }

    env.close()
    return result


seeds = range(3000, 3100)

ppo_results = [
    evaluate_episode(seed, "ppo")
    for seed in seeds
]

base_results = [
    evaluate_episode(seed, "base")
    for seed in seeds
]

print("\nPPO SMOKE TEST EVALUATION")
print(f"{'Metric':<20} {'PPO':>14} {'Base-stock':>14}")

metrics = [
    "reward",
    "profit",
    "fill_rate",
    "stockouts",
    "avg_inventory"
]

for metric in metrics:
    ppo_mean = np.mean([r[metric] for r in ppo_results])
    base_mean = np.mean([r[metric] for r in base_results])

    print(
        f"{metric:<20} "
        f"{ppo_mean:>14.2f} "
        f"{base_mean:>14.2f}"
    )


# Inspect PPO actions
all_actions = np.array([
    action
    for result in ppo_results
    for action in result["actions"]
])

values, counts = np.unique(
    all_actions,
    return_counts=True
)

top_indices = np.argsort(counts)[::-1][:10]

print("\nPPO ACTION ANALYSIS")

print(f"Mean action: {np.mean(all_actions):.2f}")
print(f"Min action: {np.min(all_actions)}")
print(f"Max action: {np.max(all_actions)}")

print("\n10 most frequent actions:")

for idx in top_indices:
    print(
        f"Order {values[idx]:2d}: "
        f"{counts[idx]} times "
        f"({100 * counts[idx] / len(all_actions):.1f}%)"
    )

print("\nPPO EVALUATION COMPLETED")
