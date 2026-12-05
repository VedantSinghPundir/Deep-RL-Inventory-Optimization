# Experimental Configurations

This is a readable index, not a replacement for the original configuration files or metadata.

## Shared inventory problem

| Setting | Value |
|---|---:|
| Episode horizon | 90 days |
| Lead time | 2 days |
| Initial inventory | 40 |
| Order actions | integers 0–40 |
| Selling price | 20 per unit sold |
| Order cost | 10 per unit ordered |
| Holding cost | 0.5 per end-of-day unit |
| Shortage penalty | 5 per unmet unit |
| Observation size | 12 |
| Demand lags | 7 |
| RL discount | 0.99 |
| Training reward scale | 0.01 |
| Parallel environments | 8 |

Orders on days 88 and 89 are blocked because they cannot arrive before termination. Evaluation reports undiscounted reward in original units.

## Seed partitions

| Purpose | Range |
|---|---|
| RL training seeds | 0–4 |
| RL tuning seeds | 100, 101 |
| Synthetic frozen final | 4000–4199 |
| Checkpoint selection/development | 5000–5099 |
| Synthetic rerun reserve | 6000–6199 |
| Baseline tuning | 7000–7099 |
| RF train | 8000–8499 |
| RF validation | 8500–8599 |
| Empirical frozen final | 24000–24199 |

Seed 9000 was used only for cleanup smoke verification.

## RL protocol

- Algorithms: Stable-Baselines3 PPO and DQN with MLP policies.
- Tuning: 12 configurations per algorithm, two tuning seeds, 300,000 steps per configuration.
- Final budgets: PPO 1.5 million requested steps; DQN 1.0 million steps.
- Final training seeds: five per algorithm and scenario.
- Selection: best mean reward on seeds 5000–5099, with final model also considered.
- Normalization: observation `VecNormalize`, saved per model; rewards are not normalized.
- Device: CPU by default; original metadata reports Torch CUDA build availability on the training host.

Exact selected hyperparameters live in `results/tuning/*_best.json` and each run's `train_summary.json`.

## Final method scope

- time-aware base-stock, including horizon taper and used as the primary comparator;
- Random Forest with calendar and lag features;
- exact finite-horizon Dynamic Programming where the assumed demand law permits it;
- PPO;
- DQN.

Internal serialized-model paths, tuning keys, and frozen result identifiers are retained for
reproducibility, while public labels use “Random Forest” or “RF.” Previously evaluated methods
remain in frozen raw CSVs and Git history but are excluded from final summaries, figures, and
conclusions.

The seasonal-shock DP ignores the hidden shock and is not an upper bound. The empirical DP is optimal only under the fitted independent weekday NB2 model.

## Empirical configuration

- primary series: `FOODS_3_555 @ CA_1`;
- fitted weekday means: stored in `historical/data/empirical/active.json`;
- episode day zero: Monday;
- cyclic observation period: 7 days for empirical, 30 for original scenarios;
- historical replay: 43 overlapping 90-day test windows, stride 7;
- sensitivities: demand world scale 1.1 and 1.2, plus parameter uncertainty from the fitted covariance.

No reward, inventory-transition, action, horizon, or lead-time value was changed for the empirical study.

