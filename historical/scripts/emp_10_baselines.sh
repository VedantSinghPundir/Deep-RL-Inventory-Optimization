#!/usr/bin/env bash
# Extension step 1: exact DP under the fitted model, RF-V2 training, baseline tuning (dev seeds only).
#   SERIES=FOODS_3_555__CA_1 ./scripts/emp_10_baselines.sh   (default: the active series)
set -euo pipefail
cd "$(dirname "$0")/.."
SERIES=${SERIES:-$(python -c "import json;d=json.load(open('data/empirical/active.json'));print(d['item_id']+'__'+d['store_id'])")}
export EMPIRICAL_PARAMS=data/empirical/params/${SERIES}.json
mkdir -p results/emp/$SERIES models/emp/$SERIES
python -m baselines.dp_optimal --kinds empirical --model-dir models/emp/$SERIES/dp --out results/emp/$SERIES/dp_reference.csv
python -m training.train_rf_v2 --scenarios empirical --model-dir models/emp/$SERIES/rf_v2
python -m evaluation.tune_baselines --scenarios empirical --rf-dir models/emp/$SERIES/rf_v2 --out-dir results/emp/$SERIES/baseline_tuning
