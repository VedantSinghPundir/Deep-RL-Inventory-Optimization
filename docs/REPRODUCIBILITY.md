# Reproducibility

## Original execution environment

Final metadata for both studies records:

- Python 3.11.17;
- Linux 6.12.113, Debian 13, glibc 2.41;
- NumPy 2.4.6;
- SciPy 1.17.1;
- pandas 3.1.0;
- scikit-learn 1.9.1;
- joblib 1.6.0;
- Gymnasium 1.4.0;
- Stable-Baselines3 2.9.0;
- PyTorch 2.14.1+cu130.

The synthetic `requirements.lock.txt` is an original environment snapshot, but it includes a non-portable local `file://` entry and GPU/environment packages. It is preserved as evidence, not presented as a portable installer.

## Cleanup verification environment

An isolated `.venv` was created inside the submission workspace. Global Python and original training environments were not modified.

- Python 3.12.10, Windows 11;
- NumPy 2.5.5;
- SciPy 1.18.1;
- pandas 3.1.2;
- scikit-learn 1.9.1;
- joblib 1.6.0;
- Gymnasium 1.4.0;
- Stable-Baselines3 2.9.2;
- PyTorch 2.15.0+cpu;
- matplotlib 3.11.2;
- pytest 9.2.0;
- CUDA unavailable.

The complete freeze is in `verification_environment_freeze.txt`. This environment verifies compatibility; it is not claimed to be the original training environment.

## Verified operations

1. Current final-scope unit suites: synthetic 32 passed (two unchanged Gymnasium warnings); historical 42 passed.
2. All 40 selected checkpoints loaded with matching VecNormalize files.
3. PPO/DQN inference was run twice on non-reserved seed 9000 for every scenario and training seed; the paired CSV hashes matched exactly.
4. Synthetic and historical main summaries were rebuilt from frozen CSVs and matched the originals after newline normalization.
5. During initial cleanup, figures were regenerated to `_verification_outputs/`. For the approved
   five-method scope, professor-facing figures were regenerated from existing result and
   learning-curve files only; no evaluation or training was run.
6. Empirical final-seed guard tests rejected non-final use and protected existing output bytes without evaluating final seeds.
7. The paper's post-hoc crossed bootstrap was rerun after adding design assertions. It verified five training seeds, 200 demand paths, unique reference rows, and complete paired coverage; the output CSV remained byte-for-byte unchanged.

## Integrity rules

- Never write to `results/final/` or the M5 `results/.../final/` directories.
- Never use seeds 4000–4199 or 24000–24199 for smoke testing.
- Always pass a new `--out` or `--out-dir` path.
- Check `FILE_MANIFEST.sha256` before and after handling artifacts.
- Treat model ZIPs and VecNormalize files as inseparable pairs.
- Do not interpret regenerated PNG/PDF byte differences across matplotlib versions as numerical-result changes; compare source CSVs and visual content.
- Run `python paper/posthoc_analysis.py` from the repository root to reproduce the paper's post-hoc uncertainty table from frozen CSVs.

## Known warnings

Gymnasium's checker warns that the observation `Box` has infinite lower and upper bounds. This is consistent with the original declared observation space; actual observations are finite and all API tests pass. Scientific logic was not changed to suppress the warning.

