# Deep Reinforcement Learning for Inventory Control

MECE-689 final project repository. This submission contains two independently executable studies comparing PPO and DQN with three strong classical/forecast-based methods in the same 90-day lost-sales setting: time-aware base-stock, Random Forest (RF), and Dynamic Programming (DP).

1. [`synthetic/`](synthetic/) — controlled stationary, overdispersed, and seasonal-plus-shock demand.
2. [`historical/`](historical/) — a Walmart M5-calibrated weekday demand model, held-out historical replay, and demand-model sensitivity analysis.

The implementations intentionally remain separate. They share research methodology but were not refactored into a common package after the experiments were completed.

## Research question and main conclusion

The project asks whether model-free PPO and DQN outperform strong inventory policies under stochastic and non-stationary demand. Across the controlled and M5-calibrated studies, PPO and DQN are competitive in some settings but do not outperform time-aware base-stock. Random Forest is also consistently strong, while DP supplies an exact fitted-model reference where its assumptions apply. DQN is less stable across training seeds. The evidence supports careful policy comparison rather than a general claim that RL is superior.

The final paper scope contains exactly five methods: **Time-aware base-stock, Random Forest, Dynamic Programming, PPO, and DQN**. Frozen CSVs and metadata retain legacy `rf_v2` identifiers and rows for previously evaluated methods as research records; professor-facing summaries and figures filter to the five selected methods without changing any retained numerical value.

## Repository map

```text
README.md                         this guide
synthetic/                        complete controlled experiment
historical/                       complete M5-calibrated experiment
docs/                             provenance, configuration, and reproducibility records
paper/                            authoritative six-page IEEE paper and post-hoc analysis
CLEANUP_REPORT.md                 conservative cleanup record
FILE_MANIFEST.sha256              SHA-256 manifest for the submission
TEST_REPORT.md                    test and model-load outcomes
REPRODUCTION_REPORT.md            commands actually verified
FINAL_REPOSITORY_CHECKLIST.md      final acceptance checklist
```

Published CSVs, selected checkpoints, VecNormalize states, learning curves, DP tables, RF models, fitted M5 parameters, and figures are included. Raw M5 data is not redistributed.

## Install

Use an isolated environment. The project was originally run with Python 3.11.17 on Linux. A separate CPU verification was completed with Python 3.12.10 on Windows.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r synthetic/requirements.txt
```

The two minimum requirement files are deliberately the same. Exact original and verification versions are recorded in [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) and [`docs/verification_environment_freeze.txt`](docs/verification_environment_freeze.txt).

## Run all tests

Run each suite from its experiment directory because the original code uses experiment-root imports.

```bash
cd synthetic
python -m pytest -q
cd ../historical
python -m pytest -q
```

Verified final-scope results on 2026-12-03: synthetic `32 passed` (two unchanged
Gymnasium warnings); historical `42 passed`.

## Inspect existing results

- Final paper: [`paper/MECE-689_Vedant_Singh_Pundir_Project_Report.pdf`](paper/MECE-689_Vedant_Singh_Pundir_Project_Report.pdf)
- Paper source and reproducibility notes: [`paper/README.md`](paper/README.md)
- Post-hoc crossed-bootstrap results: [`paper/POSTHOC_ANALYSIS.md`](paper/POSTHOC_ANALYSIS.md)
- Synthetic summary: [`synthetic/results/final/summary.md`](synthetic/results/final/summary.md)
- Synthetic figures: [`synthetic/figures/`](synthetic/figures/)
- M5 final summary: [`historical/results/emp/FOODS_3_555__CA_1/final/summary.md`](historical/results/emp/FOODS_3_555__CA_1/final/summary.md)
- M5 figures: [`historical/figures_emp/`](historical/figures_emp/)
- Fitted demand parameters: [`historical/data/empirical/`](historical/data/empirical/)

Use `FILE_MANIFEST.sha256` to verify that artifacts have not changed. The manifest is generated from exact Git-index blobs, not by recursively hashing the working directory. This prevents ignored environments, caches, verification outputs, and Git internals from entering it and keeps text-file hashes independent of host line-ending conversion.

After staging intended changes, regenerate and verify it with:

```bash
git add -A
python tools/generate_manifest.py
git add FILE_MANIFEST.sha256
python tools/generate_manifest.py --check
```

The manifest uses repository-relative POSIX paths and deliberately excludes itself to avoid a circular checksum.

## Rebuild tables without simulation or training

Write reconstructed files to a new directory; do not overwrite frozen results.

```bash
cd synthetic
python -m evaluation.summarize \
  results/final/overdispersed.csv results/final/seasonal_shock.csv results/final/stationary.csv \
  --dp-csv results/dp_reference.csv --out ../reproduced/synthetic_summary

cd ../historical
python -m evaluation.summarize \
  results/emp/FOODS_3_555__CA_1/final/nominal.csv \
  results/emp/FOODS_3_555__CA_1/final/replay.csv \
  results/emp/FOODS_3_555__CA_1/final/world_scale_1.1.csv \
  results/emp/FOODS_3_555__CA_1/final/world_scale_1.2.csv \
  results/emp/FOODS_3_555__CA_1/final/param_uncertainty.csv \
  --reference time_aware_base_stock \
  --out ../reproduced/historical_summary
```

These commands were verified against the frozen summaries.

## Reproduce the paper's post-hoc uncertainty analysis

The paper's crossed bootstrap reads the frozen final CSVs and validates five unique RL training seeds, 200 unique demand paths, unique reference-policy rows, and complete paired coverage before resampling:

```bash
python paper/posthoc_analysis.py
```

The script regenerates `paper/posthoc_two_way_uncertainty.csv` and `paper/POSTHOC_ANALYSIS.md` without training or policy evaluation.

## Regenerate figures safely

Always provide a temporary output directory:

```bash
cd synthetic
python -m evaluation.make_figures --which final ablation learning behavior \
  --out-dir ../reproduced/figures_synthetic

cd ../historical
python -m evaluation.make_figures --which emp_final emp_learning --emp-stage final \
  --out-dir ../reproduced/figures_historical
```

These commands only read existing CSVs/checkpoints. They do not rerun final seeds.

## Evaluate saved RL policies on an approved smoke seed

Seed `9000` is outside every reserved range used by these studies.

```bash
cd synthetic
python -m evaluation.evaluate_policies --scenario stationary --seeds 9000 \
  --rl-algos ppo dqn --out ../reproduced/synthetic_stationary_smoke.csv

cd ../historical
python -m evaluation.evaluate_policies --scenario empirical --seeds 9000 \
  --rl-algos ppo dqn --out ../reproduced/historical_empirical_smoke.csv
```

All 40 selected checkpoints were loaded and evaluated during verification. Do not use `final_test` or `emp_final_test` for verification.

## Dataset acquisition and preprocessing

Raw M5 files are intentionally excluded. After accepting the applicable data terms, place:

```text
historical/data/raw/m5/sales_train_evaluation.csv
historical/data/raw/m5/calendar.csv
```

Then, from `historical/`, run `./scripts/emp_00_prepare.sh`. The exact fitted parameters used by the completed experiment are already included, so raw data is not needed to inspect results or evaluate saved policies. See [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md).

## Optional full retraining — expensive

These commands are documentation only; they were not executed during cleanup.

```bash
# From synthetic/
./scripts/10_stage1_baselines.sh
SCENARIOS="seasonal_shock overdispersed stationary" ./scripts/20_tune_rl.sh
SCENARIOS="seasonal_shock overdispersed stationary" JOBS=2 ./scripts/30_train_rl_final.sh

# From historical/
./scripts/emp_10_baselines.sh
SCENARIOS=empirical ./scripts/20_tune_rl.sh
SCENARIOS=empirical SEEDS="0 1 2 3 4" JOBS=2 ./scripts/30_train_rl_final.sh
```

Do not rerun either frozen final evaluation. Existing final outputs are research records, not build products.

## Provenance and limitations

- Synthetic final results were produced at clean tag `v1-frozen` (`169181f...`).
- M5 final metadata truthfully records commit `ad10d43...`, a dirty worktree, and no tag. This limitation has not been rewritten or concealed.
- M5 contains sales but no inventory/stockout records. Sales are treated as demand, making the fitted demand level a lower bound.
- Historical replay uses 43 overlapping 90-day windows and is not a set of independent episodes.
- The fitted M5 model captures weekday variation but not observed residual autocorrelation or later demand-level drift.
- The time-aware policy has stronger structural information than model-free RL and is a reference, not a like-for-like learner.
- RL results depend on five training seeds and a limited hyperparameter search.

See [`docs/ARTIFACT_PROVENANCE.md`](docs/ARTIFACT_PROVENANCE.md), [`docs/EXPERIMENTAL_CONFIGURATIONS.md`](docs/EXPERIMENTAL_CONFIGURATIONS.md), and [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## Citations

Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). “The M5 competition: Background, organization, and implementation.” *International Journal of Forecasting*, 38(4), 1325–1336. https://doi.org/10.1016/j.ijforecast.2021.07.007

Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). “M5 accuracy competition: Results, findings, and conclusions.” *International Journal of Forecasting*, 38(4), 1346–1364. https://doi.org/10.1016/j.ijforecast.2021.11.013

Schulman, J. et al. (2017). “Proximal Policy Optimization Algorithms.” arXiv:1707.06347.

Mnih, V. et al. (2015). “Human-level control through deep reinforcement learning.” *Nature*, 518, 529–533. https://doi.org/10.1038/nature14236

