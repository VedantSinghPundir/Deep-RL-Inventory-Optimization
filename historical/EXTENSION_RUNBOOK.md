# Extension runbook (Narnia)

Branch `extension/empirical-demand`. Original code, results and `v1-frozen` tag are not modified.
Raw M5 files are only needed for step 0; the fitted parameters are already in `data/empirical/`.

```
pip install -r requirements.txt            # same environment as the original project
python -m pytest -q tests                  # expect 43 passed
# step 0 (optional: refit; needs data/raw/m5/{sales_train_evaluation.csv,calendar.csv})
./scripts/emp_00_prepare.sh
# step 1: DP, RF-V2, baseline tuning (few minutes, CPU)
./scripts/emp_10_baselines.sh
# step 2: RL tuning (12 configs x 300k steps, PPO and DQN)
SCENARIOS=empirical ./scripts/20_tune_rl.sh
# step 3: final RL training, 5 seeds
SCENARIOS=empirical SEEDS="0 1 2 3 4" JOBS=2 ./scripts/30_train_rl_final.sh
# step 4: development evaluation incl. replay and sensitivity
STAGE=dev ./scripts/emp_40_evaluate.sh
# step 5: frozen final evaluation (run once, after step 3 is final)
STAGE=final ./scripts/emp_40_evaluate.sh
```
Outputs: `results/emp/<series>/{dev,final}/summary.md` (+ CSVs). Final seeds 24000-24199 are used only by STAGE=final.
If `emp_10` finds the static B or time-aware S on a grid edge, widen that grid for `empirical` only and log it in docs/DECISION_LOG.md.
