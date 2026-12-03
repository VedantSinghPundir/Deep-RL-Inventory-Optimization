#!/usr/bin/env bash
# Development evaluation of baselines + all trained RL runs on the CHECKPOINT-SELECTION
# seeds, plus sensitivity tests for unseen shock sizes / timings. Never touches 4000-4199.
set -euo pipefail
cd "$(dirname "$0")/.."
SCENARIOS=${SCENARIOS:-"seasonal_shock"}
TAG=${TAG:-final}
mkdir -p results/dev
for sc in $SCENARIOS; do
  python -m evaluation.evaluate_policies --scenario $sc --seeds checkpoint_selection \
    --baselines static_base_stock time_aware rf_v1 rf_v2 dp always20 --rl-algos ppo dqn \
    --rl-tag $TAG --out results/dev/${sc}_all.csv
done
if [[ " $SCENARIOS " == *" seasonal_shock "* ]]; then
  for size in 6 24; do
    python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds checkpoint_selection \
      --baselines static_base_stock time_aware rf_v2 --rl-algos ppo dqn --rl-tag $TAG \
      --shock-size $size --out results/dev/seasonal_shock_shock${size}.csv
  done
  for start in 8 80; do   # outside the 15-70 range seen in training
    python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds checkpoint_selection \
      --baselines static_base_stock time_aware rf_v2 --rl-algos ppo dqn --rl-tag $TAG \
      --shock-start $start --out results/dev/seasonal_shock_start${start}.csv
  done
fi
FILES=$(ls results/dev/*_all.csv results/dev/*_shock*.csv results/dev/*_start*.csv 2>/dev/null | tr '\n' ' ')
python -m evaluation.summarize $FILES --dp-csv results/dp_reference.csv --out results/dev/summary_all
echo "Read results/dev/summary_all.md"
