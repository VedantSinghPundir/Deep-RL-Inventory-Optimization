# Controlled Synthetic Demand Experiment

This directory is the independently executable synthetic component of the professor-facing submission. Run commands from this directory. The original implementation, results, checkpoints, and protocol documents remain internally organized as they were during the experiment.

# Deep RL vs. Forecast-Based Inventory Policies under Stochastic and Non-Stationary Demand

MECE-689 (Understanding RL) term project. We ask a narrow question: on a 90-day lost-sales
inventory problem, do model-free DQN and PPO outperform strong classical and forecast-based
policies, and how close does each method get to the exact optimum?

## The problem

One product, 90 days, order lead time 2 days, starting stock 40, order size 0-40 per day
(orders on days 88-89 are blocked). Daily reward = 20 x units sold - 10 x units ordered
- 0.5 x end-of-day stock - 5 x unmet demand. The agent sees stock, pipeline, the last 7 days of
demand, and the day of the episode (12 numbers). Demand is generated from the episode seed and
does not depend on the agent's actions.

| Scenario | Demand |
|---|---|
| `stationary` | Poisson(20) |
| `overdispersed` | Negative binomial, mean 20, variance 60 |
| `seasonal_shock` | 20 + 6 sin(2 pi t / 30), plus one hidden +12 demand shock lasting 5 days, starting on a random day in 15-70 |

## Final methods

The professor-facing study reports exactly five methods: time-aware base-stock (the primary
comparator), Random Forest, exact Dynamic Programming, PPO, and DQN. Internal serialized-model
paths and frozen result identifiers remain unchanged so the retained Random Forest artifacts
still load. Development-only comparators outside the final scope remain only in frozen raw
records and Git history and are not part of the final paper comparison.

RL agents use Stable-Baselines3 with 5 training seeds each, 2 tuning seeds, 12 configurations,
and checkpoint selection on separate development seeds.

## Evaluation protocol

Separate demand-seed ranges so nothing is tuned on the test data:

| Purpose | Seeds |
|---|---|
| Baseline tuning | 7000-7099 |
| RF train / validation | 8000-8499 / 8500-8599 |
| Checkpoint selection and development tables | 5000-5099 |
| **Final test (run once, tag `v1-frozen`)** | **4000-4199** |

All policies run on the same demand seeds, so comparisons are paired. Baselines get 95% CIs
over demand seeds; RL gets t-intervals over the 5 training seeds. We call a difference real only
if that interval excludes zero. Details: `PREREG_ADDENDUM.md`.

## Main results (final test, paired reward difference vs. time-aware base-stock)

| | stationary | overdispersed | seasonal_shock |
|---|---|---|---|
| PPO | -104 | -155 | -43 |
| DQN | -146 | -123 | -46 |
| Random Forest | -51 | -81 | +1 |
| Dynamic Programming | +33 | +46 | -53 (reference ignores the shock) |

* PPO and DQN do not outperform the time-aware comparator in any final synthetic scenario.
* Random Forest is effectively tied with time-aware base-stock on seasonal-plus-shock demand;
  its paired interval includes zero.
* DP is strongest under stationary and overdispersed model assumptions, while the seasonal DP
  ignores the hidden shock and is a reference rather than an upper bound.
* Ablations (3 seeds, development seeds, seasonal_shock): removing time features costs about
  900 reward (the agent hoards stock); removing demand lags is not significant at the nominal
  shock; lower discount (gamma 0.9) hurts PPO by about 326. The lag ablation shows a damage
  at shock size 24 that disappears at a late shock day, which we cannot explain.

Honest summary: deep RL is competitive but not superior here. The value of the study is the
exact-DP ceiling and the paired, held-out evaluation, not an RL win.

## Repository layout

```
environment/   inventory simulator and demand variants
baselines/     time-aware base-stock, Random Forest, exact DP
training/      PPO/DQN training, hyper-parameter tuning, checkpoint selection callbacks
evaluation/    policy evaluation, metrics, filtered summaries, figures
configs/       single source of experiment constants (seeds, scenarios, rewards)
scripts/       numbered pipeline (below)
results/       CSV tables behind every number (dev/, tuning/, final/)
trained_models/ selected PPO/DQN models and their normalisation stats (after step 60)
figures/       report figures (PNG + PDF)
tests/         unit tests for the retained methods and shared environment
```

## Reproduce

```bash
pip install -r requirements.txt
./scripts/00_check_setup.sh                 # versions + unit tests
./scripts/10_stage1_baselines.sh            # DP reference, tuned baselines, RF
SCENARIOS="seasonal_shock" ./scripts/20_tune_rl.sh
SCENARIOS="seasonal_shock" JOBS=2 ./scripts/30_train_rl_final.sh
./scripts/40_dev_evaluate.sh                # development tables
./scripts/45_ablations.sh
./scripts/70_report_assets.sh               # figures from frozen data
```

`scripts/50_final_eval.sh` is the single frozen test run; it refuses to run unless the checkout
is clean at tag `v1-frozen` and the output files do not already exist. Re-running training with
other seeds changes the RL numbers slightly; the committed CSVs are the ones in the report.
See `RUNBOOK.md` for timings and the full order of operations.

## Limitations

Single product, one-day decisions, synthetic demand, known cost parameters. The shock scenario
has a hidden state, so the agent only sees it through demand lags. Final-test seeds were used
once; ablations and stress tests use development seeds and are labelled as such. gamma = 1.0
was not tested.
