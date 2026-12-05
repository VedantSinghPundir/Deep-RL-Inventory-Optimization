# Historical Walmart M5 Experiment

This directory is the independently executable historical component of the MECE-689 submission. It extends the completed inventory-control methodology with an empirical demand scenario calibrated to Walmart M5 unit sales. Run all commands from this directory.

## What the experiment does

- Selects item-store series using training-window demand level, activity, and zero-share only—never policy performance.
- Uses `FOODS_3_555 @ CA_1` as the primary series.
- Fits a weekday-mean NB2 demand model using a chronological 60/20/20 split.
- Retains the original 90-day inventory dynamics, costs, lead time, actions, reward, and 12-dimensional observation.
- Compares the five final methods: time-aware base-stock, Random Forest, fitted-model DP, PPO, and DQN.
- Evaluates nominal simulation, 43 held-out historical replay windows, +10%/+20% demand scale, and parameter uncertainty.

This is a real-data-calibrated simulation and historical policy replay. It is not a validation against observed inventory records: M5 has sales, not stock-on-hand, replenishment, or stockout indicators.

## Key locations

```text
analysis/                         M5 selection and demand fitting
data/empirical/                   fitted parameters and replay windows
environment/empirical_demand.py   empirical demand generator
results/emp/FOODS_3_555__CA_1/    development and final results
runs/{ppo,dqn}/empirical/final/   five selected runs per algorithm
models/emp/FOODS_3_555__CA_1/     DP and Random Forest artifacts (`rf_v2` legacy path)
figures_emp/                      final empirical figures
docs/                             dataset, model, plan, and decision records
EXTENSION_RUNBOOK.md              original experiment runbook
```

## Install and test

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

Final-scope verification on 2026-12-03: `42 passed` in an isolated CPU environment.

## Inspect completed results

- `results/emp/FOODS_3_555__CA_1/final/summary.md`
- `results/emp/FOODS_3_555__CA_1/final/*.csv`
- `figures_emp/`
- `data/empirical/active.json`

The original final metadata records commit `ad10d43edc2514b21140160b9d70403c85a559e2`, `git_dirty=true`, and no Git tag. That provenance limitation is preserved exactly.

## Rebuild the final table from frozen CSVs

```bash
python -m evaluation.summarize \
  results/emp/FOODS_3_555__CA_1/final/nominal.csv \
  results/emp/FOODS_3_555__CA_1/final/replay.csv \
  results/emp/FOODS_3_555__CA_1/final/world_scale_1.1.csv \
  results/emp/FOODS_3_555__CA_1/final/world_scale_1.2.csv \
  results/emp/FOODS_3_555__CA_1/final/param_uncertainty.csv \
  --reference time_aware_base_stock \
  --out ../reproduced/historical_summary
```

## Evaluate saved policies safely

Use a non-reserved seed and a new output path:

```bash
python -m evaluation.evaluate_policies \
  --scenario empirical --seeds 9000 --rl-algos ppo dqn \
  --out ../reproduced/historical_empirical_smoke.csv
```

Seeds 24000–24199 have already been consumed for final evaluation. Submission-copy guards reject their use without explicit final mode and refuse overwriting existing empirical final outputs.

## Raw M5 data and preprocessing

Raw data is not redistributed. Place `sales_train_evaluation.csv` and `calendar.csv` under `data/raw/m5/`, then run `./scripts/emp_00_prepare.sh`. The fitted parameters needed for evaluation are already present, so this step is optional.

See the repository-level `docs/DATA_PROVENANCE.md` for source, checksum, terms, and citations.

## Expensive optional pipeline

```bash
./scripts/emp_10_baselines.sh
SCENARIOS=empirical ./scripts/20_tune_rl.sh
SCENARIOS=empirical SEEDS="0 1 2 3 4" JOBS=2 ./scripts/30_train_rl_final.sh
STAGE=dev ./scripts/emp_40_evaluate.sh
```

Do not run `STAGE=final`; the final seeds and outputs are frozen research evidence.

## Main limitations

- Sales are treated as lower-bound demand because lost sales are unobservable.
- The test block mean is below the fitted level, indicating drift.
- Residual serial correlation is not represented by the weekday-i.i.d. NB2 model.
- Replay windows overlap and are not independent.
- M5 was acquired from a Nixtla mirror and was not byte-compared with Kaggle originals.
- The time-aware baseline uses estimated weekday structure and remains stronger than PPO/DQN in the reported comparisons.

The final paper uses time-aware base-stock as the primary comparator. Internal serialized-model
paths and frozen result identifiers remain unchanged so the retained Random Forest artifacts
still load. Previously evaluated methods remain in raw CSVs and Git history but are filtered
from professor-facing summaries and figures.

