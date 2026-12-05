#!/usr/bin/env bash
# Stage 1 + Stage 3: exact DP, Random Forest, and time-aware base-stock.
# Takes a few minutes on CPU.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results/dev
python -m baselines.dp_optimal                       # -> models/dp/*.npz, results/dp_reference.csv
python -m training.train_rf_v2                       # -> models/rf_v2/*
python -m evaluation.tune_baselines                  # -> results/baseline_tuning/*.json
for sc in seasonal_shock overdispersed stationary; do
  python -m evaluation.evaluate_policies --scenario $sc --seeds checkpoint_selection \
    --baselines time_aware rf dp \
    --out results/dev/${sc}_baselines.csv
done
python -m evaluation.summarize results/dev/*_baselines.csv --dp-csv results/dp_reference.csv \
  --out results/dev/summary_baselines
echo "Done. Read results/dp_reference.csv and results/dev/summary_baselines.md"
