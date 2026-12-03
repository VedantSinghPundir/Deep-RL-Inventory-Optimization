
from pathlib import Path

from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from environment.inventory_env import InventoryEnv
from environment.rl_wrappers import RewardScaleWrapper


def main():
    Path("models").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)

    env = Monitor(
        RewardScaleWrapper(
            InventoryEnv(),
            scale=0.01
        ),
        filename="logs/ppo_smoke_monitor.csv"
    )

    model = PPO(
        policy="MlpPolicy",
        env=env,
        learning_rate=3e-4,
        n_steps=1024,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        ent_coef=0.01,
        policy_kwargs={
            "net_arch": [64, 64]
        },
        seed=42,
        verbose=1,
        device="cuda"
    )

    print("\nStarting PPO smoke test...")

    model.learn(total_timesteps=10240)

    model.save("models/ppo_smoke")

    env.close()

    print("\nPPO SMOKE TEST COMPLETED")
    print("Model saved to models/ppo_smoke.zip")


if __name__ == "__main__":
    main()
