
from pathlib import Path

from stable_baselines3 import DQN
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.env_checker import check_env

from environment.inventory_env import InventoryEnv


def main():
    model_dir = Path("models")
    model_dir.mkdir(exist_ok=True)

    # Create and check the environment
    env = InventoryEnv()
    check_env(env, warn=True)

    # Record episode rewards and lengths
    env = Monitor(env)

    # Configure DQN
    model = DQN(
        policy="MlpPolicy",
        env=env,
        learning_rate=1e-4,
        buffer_size=10000,
        learning_starts=1000,
        batch_size=64,
        gamma=0.99,
        train_freq=4,
        gradient_steps=1,
        target_update_interval=1000,
        exploration_fraction=0.3,
        exploration_final_eps=0.05,
        policy_kwargs={
            "net_arch": [64, 64]
        },
        seed=42,
        verbose=1,
        device="cpu",
    )

    print("\nStarting DQN smoke test...")

    model.learn(total_timesteps=5000)

    model.save(model_dir / "dqn_smoke")

    print("\nDQN SMOKE TEST COMPLETED")
    print("Model saved to models/dqn_smoke.zip")

    env.close()


if __name__ == "__main__":
    main()
