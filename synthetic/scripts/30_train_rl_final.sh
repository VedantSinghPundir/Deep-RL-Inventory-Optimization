#!/usr/bin/env bash
# Train the final RL agents (scenario-adapted, Experiment B) with the tuned configs.
# Skips runs that already finished, so it is safe to re-run after an interruption.
#   SCENARIOS="seasonal_shock" SEEDS="0 1 2 3 4" JOBS=2 ./scripts/30_train_rl_final.sh
# (TIMESTEPS=20480 overrides the budget for a quick pipeline test only.)
set -euo pipefail
cd "$(dirname "$0")/.."
SCENARIOS=${SCENARIOS:-"seasonal_shock"}
ALGOS=${ALGOS:-"ppo dqn"}
SEEDS=${SEEDS:-"0 1 2 3 4"}
JOBS=${JOBS:-1}
DEVICE=${DEVICE:-cpu}
TAG=${TAG:-final}
export DEVICE TAG TIMESTEPS
export OMP_NUM_THREADS=${THREADS:-1}
mkdir -p logs/rl

run_one() {
  algo=$1; sc=$2; seed=$3
  if [ -f "runs/$algo/$sc/$TAG/seed$seed/train_summary.json" ]; then
    echo "skip $algo $sc seed$seed (done)"; return
  fi
  python -m training.train_rl --algo "$algo" --scenario "$sc" --seed "$seed" \
    --device "$DEVICE" --tag "$TAG" ${TIMESTEPS:+--timesteps $TIMESTEPS} --verbose 0 > "logs/rl/${TAG}_${algo}_${sc}_seed${seed}.log" 2>&1 \
    && echo "done $algo $sc seed$seed" || echo "FAILED $algo $sc seed$seed (see logs/rl)"
}
export -f run_one

for sc in $SCENARIOS; do for algo in $ALGOS; do for seed in $SEEDS; do
  echo "$algo $sc $seed"
done; done; done | xargs -P "$JOBS" -L 1 bash -c 'run_one $0 $1 $2'
