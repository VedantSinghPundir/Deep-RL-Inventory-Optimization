#!/usr/bin/env bash
# Regenerate every table and figure used in the report from the saved CSVs/models.
# Needs runs/ (for learning curves and the behaviour plot). Final-test seeds are NOT re-run.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m evaluation.random_baseline
python -m evaluation.make_figures --which final ablation learning behavior
echo "figures written to figures/ ; random baseline in results/dev/random_baseline.csv"
