import numpy as np
from stable_baselines3.common.callbacks import BaseCallback
from environment.inventory_env import InventoryEnv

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

            self.model.save("models/ppo_v2_best")

            print(
                f"New best model saved! "
                f"Reward={mean_reward:.2f}"
            )

        return True