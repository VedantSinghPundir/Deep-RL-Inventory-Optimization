# File Migration Plan

Status: proposal only. No move, archive, deletion, import rewrite, commit, or push has been performed.

## Preconditions

1. Obtain approval for the target structure and canonical repository.
2. Stop all processes that may write under `runs/`, `results/`, or `figures/`.
3. Create Git bundles of both repositories and verify each bundle.
4. Generate a SHA-256 manifest for every result, model, fitted-parameter, and figure file in both trees.
5. Record both worktree statuses and distinguish pre-existing user changes from migration changes.
6. Tag or otherwise name the observed M5 commit without claiming it was clean when results were produced.
7. Copy ignored M5 artifacts into a protected staging area before changing `.gitignore`.

## Migration matrix

| Current files | Proposed destination | Required updates | Reason | Reproducibility impact |
|---|---|---|---|---|
| Both `common/` copies | `src/inventory_rl/common/` | All `common.*` imports; metadata path discovery | Identical shared utilities | Low; verify metadata fields on smoke outputs |
| `configs/experiment.py` (empirical-capable version, reviewed against frozen synthetic version) | `src/inventory_rl/config.py` | All `configs.experiment` imports; tests; CLI choices | One protocol source with explicit original and empirical seed ranges | Medium; uppercase values and config hashes must be checked |
| `environment/inventory_env.py` | `src/inventory_rl/environments/inventory.py` | All environment imports, tests, SB3 loaders | One shared transition/reward implementation | High if mishandled; require fixed-demand step-by-step equivalence |
| `environment/demand_generator.py`, `demand_variants.py` | `src/inventory_rl/environments/synthetic_demand.py` | Imports in tests, RF training, tuning, evaluation | Isolate synthetic demand logic | Medium; compare generated arrays for fixed seeds |
| M5 `environment/empirical_demand.py` | `src/inventory_rl/environments/empirical_demand.py` | Parameter-path CLI/env handling | Isolate M5-fitted demand and sensitivities | Medium; compare fixed-seed arrays and PMFs |
| `environment/obs_masks.py`, `rl_wrappers.py` | `src/inventory_rl/environments/observations.py`, `wrappers.py` | Training/evaluation imports | Shared RL interface | Low; observation shape/mask tests required |
| Both `baselines/` trees | `src/inventory_rl/baselines/` | Imports and model-path arguments | Shared policy implementations with empirical extensions | Medium; compare orders/rewards on fixed paths |
| Canonical `training/train_rl.py`, `tune_rl.py`, `rl_callbacks.py`, `train_rf_v2.py` | `src/inventory_rl/training/` | Module commands and script calls | One supported training pipeline | Medium; smoke only, no expensive training |
| Canonical `evaluation/evaluate_policies.py`, `fast_sim.py`, `metrics.py`, `policies.py`, `sb3_eval.py`, `summarize.py`, `random_baseline.py` | `src/inventory_rl/evaluation/` | Imports, default artifact paths, commands | One supported evaluation stack | Medium; evaluate non-final smoke seeds and compare byte-level schemas |
| Synthetic `scripts/*.sh` | `experiments/synthetic/scripts/` | Root discovery, module names, output paths | Clear synthetic entry points | Low/medium; `bash -n` and dry-run path checks |
| M5 `scripts/emp_*.sh` | `experiments/m5/scripts/` | Root discovery, module names, data/artifact/result paths | Clear M5 entry points | Medium; add final-seed guard before any future use |
| Synthetic `results/` | `experiments/synthetic/results/` | Figure and README paths | Separate immutable published results from code | Low if copied and hash-verified |
| M5 `results/emp/FOODS_3_555__CA_1/` | `experiments/m5/results/` | Figure/summary paths; preserve original filenames in provenance map | Make ignored completed results available in a clone | Positive; must be byte-identical |
| M5 `results/tuning/*empirical*` | `experiments/m5/results/tuning/` | Training script hparam paths | Preserve tuned configs behind final models | Positive; checksum before tracking |
| Synthetic `trained_models/` | `artifacts/synthetic/selected_checkpoints/` | Evaluation defaults and export script | Keep only selected published policies in main tree | Low; validate all 30 hashes |
| M5 final `runs/{ppo,dqn}/empirical/final/seed*/` selected files | `artifacts/m5/selected_checkpoints/` | Evaluation defaults; add export/manifest command | M5 currently has no tracked selected-model export | Positive; validate all ten hashes |
| `models/dp`, `models/rf_v2`, `models/rf_stationary.joblib` | `artifacts/synthetic/{dp,random_forest}/` or reproducible release | Evaluation defaults | Required for immediate baseline evaluation | Low if hash-verified; otherwise document regeneration |
| M5 `models/emp/FOODS_3_555__CA_1/` | `artifacts/m5/{dp,random_forest}/` | Evaluation defaults | Required for M5 baseline evaluation | Positive; currently ignored |
| Synthetic `figures/` | `experiments/synthetic/figures/` | README/report links | One authoritative synthetic figure set | Low; visually inspect and hash |
| M5 `figures_emp/` | `experiments/m5/figures/` | README/report links | One authoritative empirical figure set | Low; visually inspect and hash |
| M5 `figures_main/` | Archive after comparison | Links, if any | Appears to be a second synthetic render set inside M5 copy | None if archived after hash/visual comparison |
| M5 `analysis/*.py` and tracked fitted JSON | `experiments/m5/analysis/`, `experiments/m5/data/processed/` | Script paths and environment parameter defaults | Keep preprocessing and fitted data with M5 study | Medium; refit is optional and raw data stays external |
| M5 `docs/*.md`, `EXTENSION_RUNBOOK.md` | `experiments/m5/protocol/` and `docs/data_provenance.md` | Cross-links | Preserve decision trail and limitations | Positive |
| Synthetic `PREREG*.md`, `RUNBOOK.md` | `experiments/synthetic/protocol/` | Cross-links | Preserve frozen methodology documents | None |
| Root READMEs | New root README plus experiment READMEs | All commands/links | Eliminate copied/misleading entry points | Positive |
| Tests common to both | `tests/shared/` | Imports and fixtures | One test for shared behavior | Low |
| M5-only tests and `analysis/test_censored_mle.py` | `tests/m5/` | Imports; make the analysis module package-safe | Ensure empirical code is discovered by pytest | Low |
| Synthetic-only demand/ablation tests | `tests/synthetic/` | Imports | Preserve scenario-specific coverage | Low |

## Archive candidates—not deletion candidates

| Files | Proposed archive | Why | Required proof before archiving |
|---|---|---|---|
| `training/train_dqn.py`, `train_dqn_v2.py`, `train_dqn_v3.py`, `train_ppo.py`, `train_ppo_v2.py`, `ppo_eval_callback.py` | `archive/legacy_scripts/training/` | Superseded by `train_rl.py`; not called by numbered pipeline | Confirm no report/model metadata names them as producer |
| Single-policy/compare/diagnostic scripts under synthetic `evaluation/` | `archive/legacy_scripts/evaluation/` | Superseded by unified evaluator; some are documented as loading wrong checkpoints | Record last commit and any outputs they produced |
| `make_figures_leave.py`, `make_figures_old_version.py` | `archive/legacy_scripts/figures/` | Untracked alternatives, not canonical commands | Compare outputs and preserve checksum |
| M5 `make_figures_extension.py` | `archive/legacy_scripts/figures/` | Exact duplicate of current `make_figures.py` | Redirect any command references |
| Synthetic ignored `archive/` | `archive/exploratory_outputs/synthetic/` or external bundle | Logs, code dumps, one-off launchers | Manifest contents; retain if useful for provenance |
| `extension_empirical_demand.zip` | `archive/repository_bundles/` outside normal source checkout | Redundant full nested repository with `.git` objects | Hash and verify the live M5 repo contains needed commits |
| Full tuning run directories | Versioned release/provenance bundle | Large and repetitive; selected models suffice for evaluation | Verify tuning CSVs, best config, final summaries, selected checkpoint hashes |

Generated caches (`__pycache__`, `.pytest_cache`, `.pyc`) may be removed from tracking after approval because they are reproducible build artifacts. They do not need a research archive.

## Required code changes

### Imports

Update absolute imports across source and tests to the installed `inventory_rl` namespace. Add `__init__.py` only where package semantics require it. Avoid `sys.path` manipulation; `analysis/m5_fit_demand.py` currently imports `censored_mle` as a sibling script and should use a package import after relocation.

### Paths

Replace implicit relative defaults with repository-aware or CLI-provided paths for:

- tuning JSON;
- DP/RF models;
- RL roots and selected checkpoints;
- empirical parameter JSON;
- results and figures;
- raw M5 inputs.

Every experiment wrapper should pass explicit paths. Published result metadata remains unchanged.

### Final-evaluation guard

Extend the existing guard so `emp_final_test` is treated as reserved. The M5 final wrapper should require an explicit final mode, refuse a dirty/untagged approved snapshot, and refuse existing outputs. This is a prospective safety fix only. Do not rerun seeds 24000–24199 and do not rewrite existing M5 metadata.

### Dependencies and commands

Add matplotlib to the plotting extra or requirements. Produce a clean CPU lock without local file URLs. Provide platform-neutral Python module commands; Bash wrappers may remain conveniences.

## Validation gates

The migration is complete only if all gates pass:

1. Existing `v0-audited` and `v1-frozen` object IDs are unchanged.
2. Both original Git bundles verify and remain available.
3. All frozen result/model/data/figure hashes match the pre-migration manifest.
4. All Python modules import from a clean environment.
5. The complete test suite passes, not only the subset in `00_check_setup.sh`.
6. Fixed-demand transitions and rewards match old versus new code step by step.
7. Synthetic and empirical demand arrays match for a representative set of non-final seeds.
8. Baseline actions and selected RL actions match on fixed observations/paths.
9. Development or smoke evaluation on non-final seeds produces equivalent rows within exact/deterministic expectations.
10. Figure scripts regenerate into a temporary directory without altering published figures.
11. A fresh clone contains the four M5 fitted parameter files, final CSVs/summaries, selected checkpoints, and manifest.
12. `git status` is clean after the approved migration commit; no push occurs without separate approval.

## Suggested commit sequence after approval

1. `chore(provenance): preserve repository bundles and artifact manifests`
2. `chore(history): attach empirical experiment lineage`
3. `refactor(layout): create shared package without behavior changes`
4. `refactor(experiments): separate synthetic and M5 pipelines`
5. `fix(reproducibility): protect empirical final seeds and package selected artifacts`
6. `docs: add unified install, test, data, and reproduction guide`
7. `test: verify old/new behavior and fresh-clone workflow`

Each commit should be reviewable and avoid mixing numerical artifacts with code refactors where possible.

