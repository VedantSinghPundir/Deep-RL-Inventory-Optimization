
from pathlib import Path

import numpy as np

from stable_baselines3 import DQN
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor

from environment.inventory_env import InventoryEnv
from environment.rl_wrappers import RewardScaleWrapper


class InventoryEvalCallback(BaseCallback):
    def __init__(
        self,
        eval_freq=20000,
        eval_seeds=range(3000, 3100),
        verbose=1
    ):
        super().__init__(verbose)
        self.eval_freq = eval_freq
        self.eval_seeds = list(eval_seeds)
        self.best_mean_reward = -np.inf

        self.history = []

    def _on_step(self) -> bool:
        if self.num_timesteps % self.eval_freq != 0:
            return True

        episode_rewards = []
        episode_fill_rates = []

        for seed in self.eval_seeds:
            # Original environment: no reward scaling
            env = InventoryEnv()
            obs, _ = env.reset(seed=seed)

            total_reward = 0.0
            total_demand = 0
            total_sales = 0

            while True:
                action, _ = self.model.predict(
                    obs,
                    deterministic=True
                )

                obs, reward, terminated, truncated, info = env.step(
                    int(action)
                )

                total_reward += reward
                total_demand += info["demand"]
                total_sales += info["sales"]

                if terminated or truncated:
                    break

            episode_rewards.append(total_reward)

            fill_rate = (
                total_sales / total_demand
                if total_demand > 0 else 1.0
            )
            episode_fill_rates.append(fill_rate)

            env.close()

        mean_reward = float(np.mean(episode_rewards))
        mean_fill_rate = float(np.mean(episode_fill_rates))

        self.history.append({
            "timesteps": self.num_timesteps,
            "mean_reward": mean_reward,
            "mean_fill_rate": mean_fill_rate
        })

        print(
            f"\n[DQN EVAL] Steps={self.num_timesteps} "
            f"Reward={mean_reward:.2f} "
            f"FillRate={mean_fill_rate:.4f}"
        )

        if mean_reward > self.best_mean_reward:
            self.best_mean_reward = mean_reward

            self.model.save("models/dqn_v3_best")

            print(
                f"New best model saved! "
                f"Reward={mean_reward:.2f}"
            )

        return True


def main():
    Path("models").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)

    env = Monitor(
        RewardScaleWrapper(
            InventoryEnv(),
            scale=0.01
        ),
        filename="logs/dqn_v3_monitor.csv"
    )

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
        device="cuda"
    )

    callback = InventoryEvalCallback(
        eval_freq=20000,
        eval_seeds=range(3000, 3100)
    )

    print("\nStarting DQN V3 training...")

    model.learn(
        total_timesteps=300000,
        callback=callback,
        log_interval=200
    )

    model.save("models/dqn_v3_final")

    # Save validation learning curve
    import csv

    with open(
        "logs/dqn_v3_evaluation.csv",
        "w",
        newline=""
    ) as f:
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

    print("\nDQN V3 TRAINING COMPLETED")
    print("Best: models/dqn_v3_best.zip")
    print("Final: models/dqn_v3_final.zip")
    print("Learning curve: logs/dqn_v3_evaluation.csv")


if __name__ == "__main__":
    main()