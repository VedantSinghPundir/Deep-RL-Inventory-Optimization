# Post-hoc crossed uncertainty analysis

This analysis reads the frozen final CSVs only; it does not train, evaluate, or select a policy. For each simulated setting and RL algorithm, the estimand is the grand mean of reward differences paired by demand seed against the time-aware base-stock policy. A percentile crossed bootstrap independently resamples the five training seeds and 200 demand paths. The procedure is descriptive and post hoc, not a preregistered hypothesis test; no multiplicity-adjusted p-values are claimed.

Bootstrap RNG seed: `20261206`; replicates per row: `100000`.

| Setting | Policy | Mean paired gap | 95% crossed-bootstrap interval | Relative gap |
|---|---:|---:|---:|---:|
| Synthetic stationary | PPO | -103.5 | [-115.8, -91.2] | -0.59% |
| Synthetic stationary | DQN | -145.5 | [-168.2, -122.3] | -0.83% |
| Synthetic overdispersed | PPO | -155.1 | [-183.1, -131.2] | -0.93% |
| Synthetic overdispersed | DQN | -123.0 | [-145.0, -98.8] | -0.74% |
| Synthetic seasonal shock | PPO | -43.3 | [-60.5, -26.2] | -0.25% |
| Synthetic seasonal shock | DQN | -46.0 | [-69.5, -22.8] | -0.26% |
| M5 fitted nominal | PPO | -165.9 | [-186.0, -145.5] | -0.97% |
| M5 fitted nominal | DQN | -194.7 | [-246.6, -146.4] | -1.14% |
| M5 parameter uncertainty | PPO | -164.5 | [-189.5, -139.4] | -0.96% |
| M5 parameter uncertainty | DQN | -198.2 | [-249.0, -147.4] | -1.16% |
| M5 demand scale 1.1 | PPO | -280.6 | [-324.3, -235.2] | -1.51% |
| M5 demand scale 1.1 | DQN | -248.0 | [-356.8, -146.6] | -1.33% |
| M5 demand scale 1.2 | PPO | -446.6 | [-535.6, -349.2] | -2.27% |
| M5 demand scale 1.2 | DQN | -375.2 | [-599.8, -164.1] | -1.91% |

All 14 intervals are below zero. This supports the narrow claim that neither frozen RL policy exceeds the structurally informed comparator in these seven simulated final settings. It does not establish universal inferiority of RL.

## Held-out sales replay (descriptive only)

The 43 replay windows overlap, so an independence-based confidence interval would be misleading. They are therefore summarized without inferential claims.

- PPO: mean reward 15079.7; mean gap to the time-aware reference -125.9.
- DQN: mean reward 14932.8; mean gap to the time-aware reference -272.8.

The machine-readable values are in `posthoc_two_way_uncertainty.csv`.
