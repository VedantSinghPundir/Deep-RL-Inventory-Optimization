# RUNBOOK: what was added and how to run it on Narnia

Run everything from the repository root with `python -m ...` (the packages use absolute
imports). All scripts are in `scripts/` and are safe to re-run; training skips finished runs.

## 0. One-time setup

```bash
pip install -r requirements.txt
./scripts/00_check_setup.sh          # prints versions, runs the 33 unit tests (about 1 minute)
pip freeze > requirements.lock.txt   # commit this; the audit found no pinned versions before
git add -A && git commit -m "Add fair-comparison pipeline"
```

`.gitignore` housekeeping: the file currently contains the PowerShell wrapper lines
(`@'` at the top and `'@ | Set-Content ...` at the bottom). Delete those two lines, and add
`runs/` (model files from training). Keep `results/` tracked: it holds the CSVs the report
is built from. Model hashes are recorded in each `train_summary.json`.

## 1. Order of operations

| Step | Command | Time* | What you get |
|---|---|---|---|
| A. Reference + baselines (Stage 1, 3) | `./scripts/10_stage1_baselines.sh` | ~10 min | exact DP optimum, tuned baselines, RF-V2, baseline table |
| B. Tune RL (seasonal+shock first) | `SCENARIOS="seasonal_shock" ./scripts/20_tune_rl.sh` | ~1.3 h | best PPO and DQN config (12 configs each, 2 seeds each, 300k steps) |
| C. Final RL training | `SCENARIOS="seasonal_shock" JOBS=2 ./scripts/30_train_rl_final.sh` | ~1 h | 5 seeds each of PPO (1.5M steps) and DQN (1M steps) |
| D. Look at results (Gate 3) | `SCENARIOS="seasonal_shock" ./scripts/40_dev_evaluate.sh` | ~5 min | tables on the checkpoint-selection seeds, shock-size and shock-timing tests |
| E. Repeat B to D | `SCENARIOS="overdispersed stationary"` | ~2.5 h each | the other two settings (stationary last, smaller effort is fine) |
| F. Ablations | `./scripts/45_ablations.sh` | ~1 h | no demand lags, no time features, gamma 0.9 |
| G. Freeze, then final test | see section 3 | ~5 min | the numbers for the report |

\* Times were measured on a 2-core cloud machine (PPO about 4,500 steps/s, DQN about 2,400
steps/s) and will differ on Narnia. CPU is usually faster than GPU for these small networks,
so leave `DEVICE=cpu` unless you want to test.

## 2. What to send back to me after each step

* After A: `results/dp_reference.csv` and `results/dev/summary_baselines.md`
* After B: `results/tuning/*.csv` and `results/tuning/*_best.json`
* After C/D: `results/dev/summary_all.md`, plus any `logs/rl/*.log` that shows FAILED
* Learning curves, if you want them plotted: `runs/*/*/final/seed*/eval_curve.csv`

## 3. The final test (do this once)

1. All models, tuning and configs must be final. Nothing about the methods changes after this.
2. `git add -A && git commit -m "Freeze methods" && git tag v1-frozen`
3. `./scripts/50_final_eval.sh`

`evaluate_policies` refuses seeds 4000-4199 unless `--final` is given, a clean checkout is at
tag `v1-frozen`, and the output file does not already exist. If you find a bug afterwards,
fix it, say so in the report, and re-run on the reserve seeds 6000-6199, reporting both.

## 4. What each new file does

| File | Purpose |
|---|---|
| `configs/experiment.py` | costs, seed ranges, budgets, search spaces, decision thresholds |
| `common/seeds.py`, `common/run_meta.py` | seed guards; versions, git commit and config hash saved next to every result |
| `baselines/dp_optimal.py` | exact dynamic programming (stationary, overdispersed, seasonal without shock) |
| `baselines/time_aware_base_stock.py` | base-stock whose target follows the seasonal wave, with optional end taper |
| `baselines/rf_v2.py`, `training/train_rf_v2.py` | calendar-aware Random Forest with a 3-day target |
| `evaluation/tune_baselines.py` | tunes static B, time-aware parameters and RF-V2 safety stock on seeds 7000-7099 |
| `training/train_rl.py` | one DQN/PPO run: VecNormalize, 8 parallel envs, gamma 0.99, checkpoint selection |
| `training/tune_rl.py` | equal-budget random search for DQN and PPO |
| `evaluation/evaluate_policies.py` | the one evaluation script; saves every reward component per episode |
| `evaluation/summarize.py` | report tables with paired differences and two kinds of confidence interval |
| `environment/demand_variants.py`, `environment/obs_masks.py` | shock-size/timing variants; ablation masks |
| `tests/` | 9 new test files (DP against brute force and against the simulator, and more) |

The original environment, costs, RF-V1, base-stock and old scripts are untouched. Retire
`evaluation/evaluate_ppo.py` and `evaluate_dqn.py` (they load the wrong checkpoints); keep
them only if you want the history.

## 5. Things to know before you trust a result

* **The time-aware baseline knows the seasonal wave exactly** (amplitude, period, phase). RL
  and RF-V2 must learn it from data. It is the strict reference, not a like-for-like learner;
  report it that way. It does not model the shock.
* **DP is exact only without the shock.** On `seasonal_shock` the DP row is labelled
  `dp_seasonal_ignoring_shock` and is a reference, not an upper bound.
* **VecNormalize with DQN:** observation statistics drift while the replay buffer still holds
  older normalised samples. This is a known caveat. If DQN is unstable, `--no-vecnorm` is
  available on `train_rl.py` (the observations are already roughly scaled).
* **RL training seeds must be below 1000.** Their first episode uses the seed itself as the
  demand seed, so larger values could touch a reserved evaluation range. The code enforces this.
* Hyperparameters are tuned on checkpoint-selection seeds 5000-5099 with two tuning seeds per
  configuration (100 and 101). This is cheap but still noisy; say so in the report.
* The summary tables call RL "better" or "worse" only when the confidence interval over
  training seeds excludes zero (needs at least 3 seeds), as written in `PREREG_ADDENDUM.md`.
