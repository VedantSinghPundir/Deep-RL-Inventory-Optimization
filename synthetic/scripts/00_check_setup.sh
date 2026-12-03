#!/usr/bin/env bash
# Verify the environment and run the unit tests (about 30 s). Run first on Narnia.
set -euo pipefail
cd "$(dirname "$0")/.."
python - <<'PY'
from common.run_meta import package_versions
for k, v in package_versions().items():
    print(f"{k:20s} {v}")
import torch
print("cuda available:", torch.cuda.is_available())
PY
python -m pytest tests/test_config.py tests/test_dp_optimal.py tests/test_time_aware_base_stock.py \
  tests/test_rf_v2.py tests/test_fast_sim.py tests/test_demand_variants.py \
  tests/test_evaluation_pipeline.py tests/test_rl_pipeline.py tests/test_policies.py -q
echo "SETUP OK. Now run:  pip freeze > requirements.lock.txt  and commit it."
