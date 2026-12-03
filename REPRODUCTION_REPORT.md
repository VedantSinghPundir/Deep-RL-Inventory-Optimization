# Reproduction Report

This report records what was actually reproduced during cleanup. Expensive training, baseline retraining, raw-data refitting, and frozen final evaluation were not run.

## Frozen table reconstruction

The canonical `evaluation.summarize` commands were run against existing final CSVs, writing to `_verification_outputs/`.

Results:

- synthetic regenerated `summary.md` matches `synthetic/results/final/summary.md` after newline normalization;
- synthetic regenerated `summary.csv` matches the frozen summary CSV;
- historical regenerated `summary.md` matches `historical/results/emp/FOODS_3_555__CA_1/final/summary.md` after newline normalization;
- historical regenerated `summary.csv` matches the frozen summary CSV.

This verifies the report tables without simulation or training.

## Figure regeneration

Synthetic command:

```bash
python -m evaluation.make_figures \
  --which final ablation learning behavior \
  --out-dir ../_verification_outputs/figures_synthetic
```

Generated four PNG/PDF pairs: final results, ablations, learning curves, and behavior.

Historical command:

```bash
python -m evaluation.make_figures \
  --which emp_final emp_learning --emp-stage final \
  --out-dir ../_verification_outputs/figures_historical
```

Generated two PNG/PDF pairs: empirical final results and empirical learning curves.

Published figure directories were not touched. Bitmap/PDF bytes may vary across matplotlib/platform versions; frozen source CSV hashes remained unchanged.

The regenerated synthetic and historical final-results PNGs were also inspected visually. Titles, policy labels, uncertainty intervals, axes, annotations, and captions rendered without apparent clipping or corruption.

## Saved-policy evaluation

All selected PPO/DQN models were evaluated on smoke seed 9000. Each of four scenario commands was repeated. The paired CSVs were byte-identical, demonstrating successful model/VecNormalize loading and deterministic inference in the verification environment.

No reserved seed was used:

- synthetic final 4000–4199: not executed;
- empirical final 24000–24199: not executed.

## Artifact reconstruction boundary

The following were intentionally not rerun:

- PPO/DQN tuning or training;
- RF training;
- DP generation;
- M5 selection or fitting;
- final evaluation;
- raw M5 acquisition.

Existing artifacts and documented commands make these stages inspectable and optionally reproducible, but repeating them would be expensive or would violate the frozen-final protocol.

## Environment compatibility conclusion

Models trained with Python 3.11.17, SB3 2.9.0, and Torch 2.14.1+cu130 loaded and evaluated successfully under Python 3.12.10, SB3 2.9.2, and Torch 2.15.0+cpu. This demonstrates practical forward compatibility for inspection; it does not replace the original environment record.

