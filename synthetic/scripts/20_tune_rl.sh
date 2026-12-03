#!/usr/bin/env bash
# Equal-budget hyperparameter search for PPO and DQN (12 configs x 300k steps each by default).
# Usage: SCENARIOS="seasonal_shock" ./scripts/20_tune_rl.sh   (seasonal_shock first, as advised)
# Quick pipeline test:  TUNE_ARGS="--n-configs 2 --timesteps 20480" ./scripts/20_tune_rl.sh
set -euo pipefail
cd "$(dirname "$0")/.."
SCENARIOS=${SCENARIOS:-"seasonal_shock"}
ALGOS=${ALGOS:-"ppo dqn"}
DEVICE=${DEVICE:-cpu}
export OMP_NUM_THREADS=${THREADS:-2}
mkdir -p logs/rl
for sc in $SCENARIOS; do
  for algo in $ALGOS; do
    python -m training.tune_rl --algo $algo --scenario $sc --device $DEVICE ${TUNE_ARGS:-} \
      2>&1 | tee -a logs/rl/tune_${algo}_${sc}.log
  done
done
