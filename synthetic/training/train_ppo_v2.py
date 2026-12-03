
from pathlib import Path

from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from environment.inventory_env import InventoryEnv
from environment.rl_wrappers import RewardScaleWrapper
from training.ppo_eval_callback import InventoryEvalCallback


def main():
    Path("models").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)

    env = Monitor(
        RewardScaleWrapper(InventoryEnv(), scale=0.01),
        filename="logs/ppo_v2_monitor.csv"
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
        policy_kwargs={"net_arch": [64, 64]},
        seed=42,
        verbose=1,
        device="cpu"
    )

    # Reuse the evaluation logic from DQN V3.
    callback = InventoryEvalCallback(
        eval_freq=10240,
        eval_seeds=range(3000, 3100)
    )

    print("Starting PPO V2 training...")

    model.learn(
        total_timesteps=102400,
        callback=callback,
        log_interval=10
    )

    model.save("models/ppo_v2_final")

    # Save the validation learning curve.
    import csv

    with open("logs/ppo_v2_evaluation.csv", "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "timesteps",
                "mean_reward",
                "mean_fill_rate"
            ]
        )
        writer.writeheader()
        writer.writerows(callback.history)

    env.close()
    print("PPO V2 TRAINING COMPLETED")


if __name__ == "__main__":
    main()
