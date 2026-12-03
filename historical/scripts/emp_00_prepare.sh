#!/usr/bin/env bash
# Extension step 0: select the M5 series (pre-declared rule) and fit the demand models.
# Needs data/raw/m5/{sales_train_evaluation.csv,calendar.csv}.  Writes data/empirical/*.
set -euo pipefail
cd "$(dirname "$0")/.."
python analysis/m5_select_series.py
for w in primary backup1 backup2 backup3; do python analysis/m5_fit_demand.py $w; done
PRIMARY=$(python - <<'PY'
import json; s=json.load(open("data/empirical/selection.json"))["primary"]; print(f'{s["item_id"]}__{s["store_id"]}')
PY
)
cp "data/empirical/params/${PRIMARY}.json" data/empirical/active.json
echo "active series: $PRIMARY"
