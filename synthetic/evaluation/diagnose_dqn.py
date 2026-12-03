
import numpy as np
import torch

from stable_baselines3 import DQN
from environment.inventory_env import InventoryEnv

model = DQN.load("models/dqn_smoke.zip", device="cpu")
env = InventoryEnv()

states = [
    ("No inventory", 0, 0),
    ("Low inventory", 10, 5),
    ("Medium inventory", 30, 10),
    ("High inventory", 70, 20),
]

for name, inventory, pending in states:
    env.reset(seed=42)

    env.inventory = inventory
    env.pending_order = pending

    obs = env._get_obs()

    with torch.no_grad():
        obs_tensor = torch.as_tensor(
            obs,
            dtype=torch.float32
        ).unsqueeze(0)

        q_values = model.q_net(obs_tensor)
        q_values = q_values.cpu().numpy()[0]

    best_action = int(np.argmax(q_values))

    top_actions = np.argsort(q_values)[-5:][::-1]

    print(f"\nState: {name}")
    print(f"Inventory: {inventory}")
    print(f"Pending order: {pending}")
    print(f"Best DQN action: {best_action}")

    print("Top 5 actions and Q-values:")

    for action in top_actions:
        print(
            f"  Order {action:2d}: "
            f"Q = {q_values[action]:.2f}"
        )

print("\nDQN DIAGNOSTIC COMPLETED")
