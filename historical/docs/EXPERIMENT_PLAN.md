# Experiment Plan (revised 2026-12-02): empirical scenario from M5

## Decision
**GO, with documented deviations.** The brief's rules "no sales-only data" and "do not assume unmet demand is zero" cannot both be met with any dataset found. Owner decision: use M5 item-store series (real integer units, single product at one store, scale reachable by selection), treat sales as demand, and state that fitted demand is a lower bound. Sensitivity analysis quantifies what that choice could change. The original environment, results, models and tags are untouched; all work is on branch `extension/empirical-demand`.

## What changed in the original extension (additive; 43 tests passed at that stage)
| File | Change |
|---|---|
| `environment/empirical_demand.py` (new) | NB2 demand with weekday means; "belief" (fit) vs "world" (sensitivity scale / parameter uncertainty) |
| `environment/demand_generator.py` | new branch `empirical` |
| `environment/inventory_env.py` | `empirical` added to valid scenarios; cyclic time features use period 7 for it (30 for the others). Same 12-dim observation, same dynamics, costs, lead time, actions |
| `configs/experiment.py` | `EMPIRICAL_SCENARIO`, `ALL_SCENARIOS`, `cycle_period()`, seed range `emp_final_test` 24000-24199 |
| `baselines/time_aware_base_stock.py` | expected rate = fitted weekday mean (estimated, not oracle) |
| `baselines/dp_optimal.py` | pmf for `empirical`; exact DP is optimal only under the fitted i.i.d. model |
| `baselines/rf_v2.py`, `evaluation/fast_sim.py`, `evaluation/policies.py`, `evaluation/tune_baselines.py` | calendar period parameter (7 for empirical); RF trains only on paths from the fitted (train+val) model, no test-period data |
| `evaluation/evaluate_policies.py` | `--replay` (historical held-out windows), `--world-scale`, `--param-uncertainty`, `--empirical-params` |
| `training/train_rl.py`, `training/tune_rl.py` | accept `empirical` |

## MDP vs POMDP
With the fitted model, demand is independent given the weekday and the weekday is a function of the day; the observation carries day/90 and sin/cos(2 pi day / 7), which identify the weekday, plus the last 7 demands, inventory and pipeline. The simulated problem is therefore an MDP on observable state. The real world differs (autocorrelated, drifting demand), which is why the historical replay is reported separately: there the problem is misspecified, not a clean MDP. The observation contains no future information (tested).

## Evaluation protocol
1. Final-scope baselines (time-aware with estimated rates, Random Forest, exact DP under the fitted model) tuned on seeds 7000-7099; Random Forest trained on 8000-8499. The retained tuned values lie inside their grids (time-aware S=19, RF S=18). Frozen raw files also contain previously evaluated methods that are excluded from final reporting.
2. RL: PPO and DQN, 12-config equal-budget search (300k steps, tuning seeds 100/101), final 5 training seeds, same budgets as the original (PPO 1.5M, DQN 1.0M).
3. Development evaluation on seeds 5000-5099; frozen final evaluation on 24000-24199, run once.
4. Four worlds, all with frozen policies: nominal fitted world; historical replay on 43 held-out 90-day windows (overlapping, stride 7, so not independent); world-scale 1.1 and 1.2 (demand underestimated by 10%/20%); parameter-uncertainty paths.
5. Metrics: existing reward, profit, fill rate, stockout days, average inventory; paired differences with 95% CIs (demand-seed CI for baselines, training-seed CI for RL as in `evaluation/summarize.py`).
6. Negative results are reported as they are.

## Preliminary baseline results (development seeds, 100 simulated paths; no RL yet)
Nominal: DP under fitted model 17,312; time-aware 17,245; Random Forest 17,188. Replay (43 windows): time-aware 15,206; DP 15,188; Random Forest 15,123. These are development numbers, not final results.

## Limits (state in the paper)
Sales used as demand (lower bound); one series is the primary experiment, others baselines-only; i.i.d. fitted model vs autocorrelated real data; level drift (test block mean 18.3 vs fitted 20.2); aggregation not used; M5 obtained from a mirror; no inventory records, so this is a real-data-calibrated simulation, not a validation on real inventory records.
