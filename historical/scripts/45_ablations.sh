#!/usr/bin/env bash
# Stage 6 / Tier 1 ablations on seasonal_shock, with the tuned config and the same seeds:
# remove demand lags, remove time features, and gamma = 0.9 vs 0.99.
set -euo pipefail
cd "$(dirname "$0")/.."
ALGOS=${ALGOS:-"ppo dqn"}
SEEDS=${SEEDS:-"0 1 2"}
DEVICE=${DEVICE:-cpu}
export OMP_NUM_THREADS=${THREADS:-1}
mkdir -p logs/rl
for algo in $ALGOS; do for seed in $SEEDS; do
  for abl in no_lags no_time; do
    [ -f runs/$algo/seasonal_shock/abl_$abl/seed$seed/train_summary.json ] || \
    python -m training.train_rl --algo $algo --scenario seasonal_shock --seed $seed \
      --ablation $abl --tag abl_$abl --device $DEVICE ${TIMESTEPS:+--timesteps $TIMESTEPS} --verbose 0 \
      > logs/rl/abl_${abl}_${algo}_seed$seed.log 2>&1
  done
  [ -f runs/$algo/seasonal_shock/abl_gamma0.9/seed$seed/train_summary.json ] || {
    python - <<PY > /tmp/hp_gamma_$algo.json
import json
hp = json.load(open("results/tuning/${algo}_seasonal_shock_best.json"))["hparams"]
hp["gamma"] = 0.9
print(json.dumps(hp))
PY
    python -m training.train_rl --algo $algo --scenario seasonal_shock --seed $seed \
      --hparams-json /tmp/hp_gamma_$algo.json --tag abl_gamma0.9 --device $DEVICE ${TIMESTEPS:+--timesteps $TIMESTEPS} --verbose 0 \
      > logs/rl/abl_gamma0.9_${algo}_seed$seed.log 2>&1
  }
done; done
for tag in abl_no_lags abl_no_time abl_gamma0.9; do
  python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds checkpoint_selection \
    --baselines static_base_stock time_aware --rl-algos ppo dqn --rl-tag $tag \
    --out results/dev/ablation_${tag}.csv
done
echo "Compare results/dev/ablation_*.csv against results/dev/seasonal_shock_all.csv (tag final)."
