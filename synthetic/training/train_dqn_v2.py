
import torch
from pathlib import Path

from stable_baselines3 import DQN
from stable_baselines3.common.monitor import Monitor

from environment.inventory_env import InventoryEnv
from environment.rl_wrappers import RewardScaleWrapper


def main():
    Path("models").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)

    print("CUDA available:", torch.cuda.is_available())

    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))

    # 1. Create environment
    env = InventoryEnv()
    env = RewardScaleWrapper(env, scale=0.01)
    env = Monitor(env, filename="logs/dqn_v2_monitor.csv")

    # 2. Initialize DQN model
    model = DQN(
        policy="MlpPolicy",
        env=env,
        learning_rate=1e-4,
        buffer_size=50000,
        learning_starts=5000,
        batch_size=64,
        gamma=0.99,
        train_freq=4,
        gradient_steps=1,
        target_update_interval=1000,
        exploration_fraction=0.5,
        exploration_final_eps=0.05,
        policy_kwargs={"net_arch": [64, 64]},
        seed=42,
        verbose=1,
        device="cuda",
    )

    # 3. Model now exists, so we can inspect its device
    print("DQN device:", model.device)

    # 4. Train
    print("\nStarting DQN V2 training...")
    model.learn(
        total_timesteps=100000,
        log_interval=100
    )

    # 5. Save
    model.save("models/dqn_v2")

    env.close()

    print("\nDQN V2 TRAINING COMPLETED")
    print("Model saved to models/dqn_v2.zip")


if __name__ == "__main__":
    main()
