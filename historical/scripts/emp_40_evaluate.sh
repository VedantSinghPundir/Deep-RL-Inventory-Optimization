#!/usr/bin/env bash
# Extension step 4: evaluation on simulated paths, historical replay and sensitivity.
#   STAGE=dev   -> development seeds 5000-5099 (never the final seeds)
#   STAGE=final -> seeds 24000-24199 (run ONCE after RL training is frozen)
# Requires the active series only (RL runs exist for that series). Baselines-only: RL=0.
set -euo pipefail
cd "$(dirname "$0")/.."
SERIES=${SERIES:-$(python -c "import json;d=json.load(open('data/empirical/active.json'));print(d['item_id']+'__'+d['store_id'])")}
STAGE=${STAGE:-dev}; TAG=${TAG:-final}; RL=${RL:-1}; FINAL_ARG=""
export EMPIRICAL_PARAMS=data/empirical/params/${SERIES}.json
SEEDS=checkpoint_selection
if [ "$STAGE" = final ]; then
  SEEDS=emp_final_test
  FINAL_ARG=--final
fi
OUT=results/emp/$SERIES/$STAGE; mkdir -p $OUT
BASE="--scenario empirical --baselines static_base_stock time_aware rf_v2 dp always20 --tuning-dir results/emp/$SERIES/baseline_tuning --dp-dir models/emp/$SERIES/dp"
[ "$RL" = 1 ] && BASE="$BASE --rl-algos ppo dqn --rl-tag $TAG"
python -m evaluation.evaluate_policies $BASE --seeds $SEEDS $FINAL_ARG --out $OUT/nominal.csv
python -m evaluation.evaluate_policies $BASE --seeds $SEEDS $FINAL_ARG --replay --out $OUT/replay.csv
for s in 1.1 1.2; do
  python -m evaluation.evaluate_policies $BASE --seeds $SEEDS $FINAL_ARG --world-scale $s --out $OUT/world_scale_$s.csv
done
python -m evaluation.evaluate_policies $BASE --seeds $SEEDS $FINAL_ARG --param-uncertainty --out $OUT/param_uncertainty.csv
python -m evaluation.summarize $OUT/nominal.csv $OUT/replay.csv $OUT/world_scale_*.csv $OUT/param_uncertainty.csv \
  --reference static_base_stock time_aware_base_stock --out $OUT/summary
echo "Read $OUT/summary.md"
