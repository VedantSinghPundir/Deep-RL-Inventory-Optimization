
from stable_baselines3 import DQN

from environment.inventory_env import InventoryEnv
from baselines.base_stock import base_stock_policy


model = DQN.load("models/dqn_v2.zip", device="cpu")

env = InventoryEnv()

test_states = [
    ("Empty inventory", 0, 0),
    ("Critical stock", 5, 10),
    ("Low stock", 15, 20),
    ("Moderate stock", 30, 15),
    ("Well stocked", 50, 20),
    ("Excess inventory", 80, 20),
]

print(
    f"{'State':<20} {'Inventory':>10} "
    f"{'Pending':>10} {'DQN':>8} {'Base':>8}"
)

for name, inventory, pending in test_states:
    env.reset(seed=42)

    env.inventory = inventory
    env.pending_order = pending

    observation = env._get_obs()

    dqn_action, _ = model.predict(
        observation,
        deterministic=True
    )

    base_action = base_stock_policy(
        inventory=inventory,
        pending_order=pending,
        B=72
    )

    print(
        f"{name:<20} {inventory:>10} "
        f"{pending:>10} "
        f"{int(dqn_action):>8} "
        f"{base_action:>8}"
    )

print("\nDQN ACTION COMPARISON COMPLETED")