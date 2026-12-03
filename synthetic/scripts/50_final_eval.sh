#!/usr/bin/env bash
# THE FINAL TEST: seeds 4000-4199, run once. Requires a clean checkout at git tag v1-frozen:
#   git add -A && git commit -m "Freeze methods" && git tag v1-frozen
# Everything (models, tuning, configs) must be final before you run this.
set -euo pipefail
cd "$(dirname "$0")/.."
SCENARIOS=${SCENARIOS:-"seasonal_shock overdispersed stationary"}
mkdir -p results/final
for sc in $SCENARIOS; do
  python -m evaluation.evaluate_policies --scenario $sc --seeds final_test --final \
    --baselines static_base_stock time_aware rf_v1 rf_v2 dp always20 --rl-algos ppo dqn \
    --out results/final/${sc}.csv
done
python -m evaluation.summarize results/final/*.csv --dp-csv results/dp_reference.csv \
  --out results/final/summary
