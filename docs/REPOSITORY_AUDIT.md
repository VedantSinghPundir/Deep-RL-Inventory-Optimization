# Repository Audit

Audit date: 2026-12-02  
Scope: read-only assessment of both repository copies under this workspace. The only files created by this phase are the four requested audit/planning documents at the workspace root.

> This is a historical pre-cleanup audit. The approved submission scope now reports exactly
> time-aware base-stock, Random Forest, Dynamic Programming, PPO, and DQN. References below
> to other policies describe the source repositories as they existed during the audit; their
> frozen result rows remain provenance records, not final-paper comparisons.

## Executive assessment

The work contains two completed studies with a credible shared methodology, but it is not yet a submission-ready repository. The synthetic study is the stronger reproducibility anchor: its final CSV metadata points to a clean `v1-frozen` checkout, selected RL models are tracked, and the original history and tags exist. The M5 study is scientifically documented and its available checkpoint hashes are internally consistent, but its final results and RL checkpoints are ignored by Git, its final metadata records a dirty untagged checkout, and its reserved final seed range is not protected by the same code guard used by the synthetic study.

The safest cleanup is therefore a provenance-preserving consolidation, not a deletion pass. Use the synthetic repository as the canonical Git lineage, preserve both existing histories, import the additive M5 implementation, retain frozen results byte-for-byte, and archive—not erase—legacy launchers and exploratory outputs.

## Audit boundary and methods

Inspected:

- all visible and ignored files, including source, scripts, tests, results, figures, models, run outputs, caches, archives, and nested Git directories;
- both Git histories, branches, tags, worktree status, tracking/ignore state, and result metadata;
- Python imports, configuration constants, shell pipelines, model/result layouts, and documentation;
- SHA-256 equality for corresponding and duplicate files, plus recorded-versus-actual hashes for final RL checkpoints;
- final CSV schemas, row counts, policies, demand-seed counts, and training-seed counts.

No training or evaluation was initiated. All 122 Python files parse successfully with Python's AST parser. The test suites could not be executed because the active interpreter (`C:\Program Files\Python312\python.exe`) does not have `pytest` installed. No dependency installation was attempted.

## Physical and Git layout

The workspace root is not a Git repository. It contains two independent nested repositories:

| Study | Path | Branch / HEAD | Tags | Approx. non-Git contents |
|---|---|---|---|---:|
| Synthetic demand | `RL_Project_Implementation_GPT/` | `main` at `adf270e` | `v0-audited`, `v1-frozen` | 2,943 files, 260 MiB |
| Walmart M5 | `extension_run/extension/` | `extension/empirical-demand` at `ad10d43` | none | 912 files, 101 MiB |

Synthetic history is intact from `a725ea7` through `adf270e`. `v1-frozen` points to `169181f` ("Freeze methods and ablation results"). The M5 repository has three commits; its root commit explicitly says the earlier project history was not available in that copy. There is no configured remote in the M5 copy.

Both worktrees are dirty. This matters because result metadata captures Git state.

- Synthetic: modified figure-generation code and figures, executable-bit changes on shell scripts, plus untracked old figure scripts, an empirical extension ZIP, and alternative figures.
- M5: tracked bytecode files are currently deleted, figure-generation code is modified, shell executable bits changed, and empirical logs/figures are untracked.

These pre-existing changes were not altered during this audit.

## Pipeline 1: controlled synthetic demand

### Flow

1. `configs/experiment.py` fixes environment constants, costs, demand parameters, seed partitions, tuning grids, RL budgets, and hyperparameter spaces.
2. `environment/inventory_env.py` implements the 90-day lost-sales MDP with two-day lead time, discrete orders 0–40, 12-dimensional observation, and the frozen reward calculation.
3. `environment/demand_generator.py` supplies stationary Poisson, overdispersed negative-binomial, and seasonal-plus-hidden-shock demand.
4. At audit time, multiple classical policies were implemented in `baselines/`; the approved submission retains time-aware base-stock, Random Forest (the serialized RF-V2 implementation), and dynamic programming.
5. `scripts/10_stage1_baselines.sh` builds DP/RF artifacts, tunes baselines on seeds 7000–7099, and creates development comparisons.
6. `training/tune_rl.py` and `training/train_rl.py` tune and train PPO/DQN using Stable-Baselines3, VecNormalize, five final training seeds, and checkpoint selection seeds 5000–5099.
7. `evaluation/evaluate_policies.py` evaluates all policies on paired demand paths and writes episode-level CSV plus metadata. `evaluation/summarize.py` separates demand-seed and training-seed uncertainty.
8. `scripts/50_final_eval.sh` uses seeds 4000–4199. The Python evaluator requires `--final`, a clean `v1-frozen` checkout, and a non-existing output unless overwrite is explicitly allowed.
9. `scripts/60_export_models.sh` copies selected RL checkpoints into `trained_models/`; `scripts/70_report_assets.sh` regenerates figures from saved data and run curves.

### Evidence and integrity

- Final CSVs contain 3,200 rows per scenario, eight policies, 200 demand seeds, and five PPO/DQN training seeds.
- All three final metadata files record commit `169181f`, tag `v1-frozen`, `git_dirty=false`, config hash `52ed3bc5022d`, and seeds 4000–4199.
- Thirty final RL runs are present (PPO and DQN × three scenarios × five seeds). All 30 recorded `best_model_sha256` values match the available files, and all have VecNormalize state.
- Selected checkpoints are also exported under `trained_models/` (120 tracked files). Full `runs/` contains both tracked summaries/curves and ignored binary checkpoints.
- `models/` (DP and RF artifacts, about 50 MiB) is ignored and untracked. It can be regenerated by the baseline stage, but a fresh clone cannot immediately rerun evaluation until that stage is completed.

### Synthetic-study risks

1. The current checkout is not the frozen checkout that produced final results. The results themselves retain correct frozen metadata, but the README should distinguish “inspect committed results” from “reproduce at the frozen tag.”
2. `requirements.txt` omits `matplotlib`, although figure generation imports it. The lock file contains a non-portable local `packaging @ file:///...` entry and many environment-specific packages.
3. The full test directory contains more tests than `scripts/00_check_setup.sh` invokes; the README's “33 tests” can drift from the actual suite.
4. Baseline model binaries are ignored. This is acceptable only if regeneration time and exact software constraints are documented and their hashes are captured.
5. Old standalone PPO/DQN trainers and evaluators remain beside the canonical pipeline. The runbook already states that `evaluate_ppo.py` and `evaluate_dqn.py` load the wrong checkpoints; they must not appear as supported commands.

## Pipeline 2: Walmart M5 historical retail sales

### Flow

1. `analysis/m5_select_series.py` applies a predeclared training-window selection rule to M5 `sales_train_evaluation.csv` and `calendar.csv`.
2. `analysis/m5_fit_demand.py` performs chronological 60/20/20 train/validation/test splitting and selects a constant-mean or weekday-mean NB2 model by validation log likelihood. `analysis/censored_mle.py` contains the count-model fitting utilities.
3. `data/empirical/selection.json` records the selection; `data/empirical/params/*.json` and `active.json` store fitted parameters and held-out replay windows. The primary series is `FOODS_3_555 @ CA_1`.
4. `environment/empirical_demand.py` generates fitted weekday NB2 demand and supports parameter-uncertainty and +10%/+20% world-scale sensitivity. `inventory_env.py` uses period-seven time features only for the empirical scenario; costs, reward, actions, lead time, and inventory dynamics remain shared.
5. Baselines, PPO/DQN training, checkpoint selection, and summary statistics reuse the synthetic pipeline. Empirical-specific DP and time-aware policies use fitted—not oracle—weekday rates.
6. `scripts/emp_40_evaluate.sh` produces nominal simulated results, 43 held-out historical replay windows, two demand-scale sensitivities, and parameter-uncertainty results.

### Evidence and integrity

- The primary final nominal CSV has 3,000 rows, seven policies, 200 demand seeds, and five PPO/DQN training seeds. Replay has 645 rows over 43 windows.
- Ten final M5 RL runs are present. All ten recorded best-checkpoint SHA-256 values match the available files and all have VecNormalize state.
- The fitted parameter files and selection record are tracked. Raw M5 files are absent, intentionally ignored, and required only to repeat series selection/refitting.
- Documentation explicitly states the key limitation: M5 has sales but not inventory/stockout data, so sales are treated as a lower bound on demand. The work is a real-data-calibrated simulation plus historical replay, not validation on observed inventory operations.

### M5-study risks

1. **Critical: final empirical CSVs, summaries, tuning outputs, DP/RF models, and all RL checkpoints are ignored by Git.** A clone of the M5 repository does not contain the completed study's main artifacts.
2. **Critical: empirical final evaluation is not protected by the frozen-final guard.** `emp_40_evaluate.sh` selects `emp_final_test` but does not pass `--final`; `evaluate_policies.py` only guards `final_test` (4000–4199), not `emp_final_test` (24000–24199). Existing final outputs must not be rerun or overwritten; the guard should be fixed only for future protection.
3. All five empirical final metadata files record commit `ad10d43`, no tag, and `git_dirty=true`. This does not invalidate the numerical files, but it weakens provenance. Preserve the files and disclose the state; do not fabricate a clean provenance retroactively.
4. Development and final `replay.csv` are byte-identical. That is expected because replay uses the same 43 fixed held-out windows, but storing it twice is redundant and can mislead readers into thinking it is a second holdout.
5. There is no lock file for the M5 environment. Its minimum requirements also omit `matplotlib`.
6. The root README and RUNBOOK are mostly copied from the synthetic repository. A professor could follow the wrong pipeline unless `EXTENSION_RUNBOOK.md` is discovered.
7. Data provenance is documented, including the Nixtla mirror SHA-256, but there is no automated acquisition/checksum step or concise data license/citation file.
8. Forty `.pyc` files were committed in the M5 history and are now deleted in the working tree. They are generated artifacts and should be removed from future tracking after approval.

## Duplication, obsolescence, and clutter

Content hashing found 59 same-relative-path identical files across the two copies, including 42 source/document/script files. Fourteen same-relative-path source/document files differ because of empirical support or later figure work. These 14 must be reviewed as a delta; directory-level replacement is unsafe.

High-confidence duplicate or archive candidates:

| Candidate | Evidence | Recommendation |
|---|---|---|
| Two copies of shared packages and scripts | 42 identical source/docs/scripts; 14 intentional empirical deltas | Consolidate into one shared package using the empirical-capable superset, verified against synthetic tests |
| `extension_run/extension/evaluation/make_figures_extension.py` | SHA-256 identical to the current `make_figures.py` | Archive one copy after commands are redirected |
| `RL_Project_Implementation_GPT/evaluation/make_figures_leave.py` and `make_figures_old_version.py` | Untracked, explicitly named as alternatives/old versions, no canonical script references | Archive with a note; do not delete during migration |
| `extension_empirical_demand.zip` | Untracked transport archive containing a complete nested repository including `.git` objects | Move outside the deliverable or into a checksummed provenance archive; never unpack into the final tree |
| `archive/` scratch scripts, code dumps, and logs | Already ignored; superseded by numbered pipeline and structured results | Retain outside the professor-facing tree or in a clearly labeled provenance bundle |
| `__pycache__/`, `.pytest_cache/`, tracked `.pyc` | Generated, platform/interpreter-specific | Remove from tracking after approval; ignore consistently |
| `runs/**/best_model` equal to `final_model` in some runs | Hash equality for many runs; expected when the final checkpoint was selected | Do not deduplicate blindly. Preserve final selected artifacts and manifests; archive full tuning runs separately |
| M5 `dev/replay.csv` and `final/replay.csv` | Exact SHA-256 equality | Store one immutable replay result and reference it from both reports, while retaining original hashes |
| `figures/`, `figures_main/`, `figures_emp/` | Multiple report-output locations with overlapping roles | Keep one figures directory per experiment; archive superseded render variants after visual verification |

Legacy Python scripts are not assumed unnecessary merely because they are old. The standalone `training/train_dqn*.py`, `training/train_ppo*.py`, `training/train_rf.py`, and numerous `evaluation/compare_*`, `diagnose_*`, and single-policy evaluators should be classified as “legacy exploratory” because the numbered pipeline and runbook no longer call them. Preserve them in an archive until their provenance value is reviewed.

## Dependency audit

All nine direct minimum dependencies are used directly or are core runtime dependencies: NumPy, SciPy, pandas, scikit-learn, joblib, Gymnasium, Stable-Baselines3, PyTorch, and pytest. No direct requirement is proven unused.

`matplotlib` is used but missing from both minimum requirement files. The synthetic lock includes it, but the lock is an environment snapshot rather than a portable lock: it includes CUDA packages, ALE, OpenCV, pygame, TensorBoard, and other packages not imported by this project, plus a local file URL. These may be transitive or environment contamination; remove them only by resolving a clean environment and running the full tests/figure pipeline, not by guesswork.

## Documentation audit

Strong existing documentation includes the synthetic README, runbook, preregistration addendum, dataset audit, empirical experiment plan, decision log, and demand-model analysis. The main issues are duplication and status ambiguity:

- the M5 repository's top-level README still describes the synthetic study;
- `PREREG_ADDENDUM.md` is copied unchanged into the M5 repo and does not freeze the empirical final protocol;
- commands assume Bash although the current audit host is Windows;
- no single root page explains that there are two studies, their shared components, their artifact provenance, and which commands are cheap versus expensive;
- no artifact manifest provides checksums for final results, selected models, fitted parameters, and figures.

## Overall priority

1. Preserve and checksum the ignored M5 final results/checkpoints before any reorganization.
2. Protect the empirical final seed range against reuse and document the existing dirty/untagged provenance without rerunning it.
3. Consolidate shared code while retaining both histories and frozen tags.
4. Create one install/test path and separate lightweight reproduction from expensive retraining.
5. Archive proven legacy/generated clutter only after the canonical commands and hashes are verified.

