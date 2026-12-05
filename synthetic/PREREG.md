# MECE-689 Inventory RL - Experimental Protocol

> Historical protocol record. This document predates the approved five-method final scope.
> It is preserved to document decisions before results; the final paper reports only
> time-aware base-stock, Random Forest, Dynamic Programming, PPO, and DQN.

## Project
Evaluating Deep Reinforcement Learning Against Forecast-Based Inventory Policies Under Stochastic and Non-Stationary Demand

## Status
Protocol under development. Awaiting Professor Baheri's guidance on experimental scope.

## Existing experiments
DQN and PPO trained on stationary demand.
Base-stock and Random Forest baselines evaluated.
Zero-shot robustness experiments completed.
Scenario-specific base-stock tuning completed.

## Proposed future seed allocation
- RL checkpoint selection: 5000-5099
- Baseline tuning: 7000-7099
- Final held-out evaluation: 4000-4199

These ranges are reserved and must not be used for training or exploratory analysis.

## Pending decisions
- Whether to prioritize scenario-specific RL training
- Whether to implement RF-V2
- Number of independent RL training seeds
- Whether to include dynamic programming
- Final evaluation metrics and comparison criteria

## Scientific integrity
- Do not change the environment or costs to favor RL.
- Do not tune methods using final evaluation seeds.
- Report negative results.
- Separate zero-shot and scenario-adapted evaluations.
- Record source-code versions and training configurations.
