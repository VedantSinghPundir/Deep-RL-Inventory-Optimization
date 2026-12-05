# Reproducibility Checklist

## Current submission update (2026-12-03)

- [x] Final reporting scope is exactly time-aware base-stock, Random Forest, Dynamic Programming, PPO, and DQN.
- [x] Frozen raw result files and protected model artifacts are unchanged; filtered summaries preserve internal identifiers.
- [x] Synthetic final-scope suite passed: 32 tests with two unchanged Gymnasium bounds warnings.
- [x] Historical final-scope suite passed: 42 tests.
- [x] Public `time_aware rf dp` evaluation interface passed on non-reserved development seeds in both studies.
- [x] Professor-facing summaries and figures contain only retained methods and were rebuilt from existing data.
- [x] No training or reserved final evaluation was run.
- [ ] User approval is required before committing; pushing remains separately prohibited.

The remaining sections are the original audit-era checklist and are retained as a provenance
record; unchecked items do not override the completed submission evidence above.

This checklist distinguishes the current audited state from work proposed after approval.

## Current audit status

- [x] Two experiment pipelines identified and traced.
- [x] Synthetic frozen tag identified: `v1-frozen` → `169181f`.
- [x] Synthetic final metadata verified as clean, tagged, config hash `52ed3bc5022d`, seeds 4000–4199.
- [x] Synthetic final CSV shape verified: 3 scenarios × 3,200 rows, 200 demand seeds, five RL training seeds.
- [x] Thirty synthetic final best-checkpoint hashes match available files.
- [x] M5 primary series and fitted-data provenance identified: `FOODS_3_555 @ CA_1`.
- [x] M5 final CSV shape verified: 3,000 nominal rows and 645 replay rows, five RL training seeds.
- [x] Ten M5 final best-checkpoint hashes match available files.
- [x] All 122 Python files parse successfully.
- [ ] Unit tests executed in the audit environment. Blocked: active Python has no pytest; no packages were installed.
- [ ] Shell scripts syntax-checked on a native Bash environment.
- [ ] Fresh-clone reproduction verified. Not currently possible for M5 because main artifacts are ignored.

## Repository and provenance

- [ ] Back up each repository with a verified `git bundle` before migration.
- [ ] Record branch, tag, HEAD, remote, and dirty-state reports for both repositories.
- [ ] Preserve `v0-audited` and `v1-frozen` at their existing object IDs.
- [ ] Preserve the M5 three-commit lineage without squash or rebase.
- [ ] Create a new, clearly named M5 artifact-snapshot tag after approval; do not imply the original final run was clean/tagged.
- [ ] Generate and review `MANIFEST.sha256` for final results, selected models, fitted parameters, and figures.
- [ ] Record the mapping from old paths to new paths.
- [ ] Keep pre-existing user changes separate from restructuring changes.
- [ ] Do not commit or push until the user approves the staged changes.

## Environment installation

- [ ] Declare a supported Python version range.
- [ ] Add matplotlib to plotting dependencies.
- [ ] Separate core, RL, plotting, and test dependency groups.
- [ ] Generate a portable CPU lock in a clean environment.
- [ ] Ensure the lock has no local `file://` references.
- [ ] Record OS, Python, pip/resolver, and lock-file hash.
- [ ] Verify `pip install -e .[rl,plots,test]` or the chosen equivalent in a fresh environment.
- [ ] Print package versions in the setup check.

## Tests

- [ ] Run the complete test suite with cache/bytecode behavior controlled.
- [ ] Confirm test discovery includes synthetic, shared, empirical, and censored-MLE tests.
- [ ] Verify environment API with Gymnasium's checker.
- [ ] Verify fixed-demand transition order, lead time, terminal-order blocking, reward components, and observation shape.
- [ ] Verify synthetic demand determinism for fixed seeds.
- [ ] Verify empirical demand determinism, weekday period, PMF normalization, world scale, and parameter uncertainty.
- [ ] Verify fast simulator equals the environment.
- [ ] Verify RF features use only past demand.
- [ ] Verify VecNormalize is saved/loaded with every RL model.
- [ ] Verify final/test seed ranges are disjoint and guarded, including `emp_final_test`.
- [ ] Add a test that empirical final outputs cannot be overwritten accidentally.

## Data and preprocessing

- [x] Fitted parameter files and series selection are present.
- [x] Dataset limitations are documented: M5 sales are treated as lower-bound demand; no inventory/stockout observations.
- [ ] Add `experiments/m5/data/README.md` with source URL/mirror, citation, license, expected filenames, sizes, and SHA-256.
- [ ] Verify the documented M5 ZIP hash against the actual acquisition used.
- [ ] Document that Kaggle originals were not compared with the mirror.
- [ ] Provide a checksum-verifying acquisition/preparation command, or explicit manual instructions if redistribution is prohibited.
- [ ] Run selection/refitting only in a separate temporary output directory during verification.
- [ ] Compare regenerated fitted parameters with committed parameters and explain any software-version sensitivity.
- [ ] Never commit raw M5 files if licensing prohibits redistribution.

## Synthetic experiment

- [x] Protocol constants and seed ranges centralized.
- [x] Final results tied to clean `v1-frozen` metadata.
- [x] Five final training seeds per PPO/DQN/scenario are available.
- [ ] Verify selected models exported under `trained_models/` match corresponding run summaries and manifest.
- [ ] Decide whether DP/RF artifacts are tracked or regenerated; document time and exact command either way.
- [ ] Mark standalone legacy trainers/evaluators unsupported in the main README.
- [ ] Provide commands for: tests, baseline regeneration, development evaluation, figure regeneration, and optional full retraining.
- [ ] Ensure no normal command reruns the frozen final seeds.

## M5 experiment

- [x] Selection rule, chronological split, demand model, replay, and sensitivities documented.
- [x] Five final training seeds per PPO/DQN are present locally.
- [ ] Track or release the final M5 CSVs, summaries, tuning JSON, selected checkpoints, VecNormalize files, DP table, and RF model.
- [ ] Preserve existing M5 final artifacts byte-for-byte and record hashes before moving.
- [ ] Add a provenance note that final metadata reports `ad10d43`, no tag, and `git_dirty=true`.
- [ ] Fix the prospective final guard to cover seeds 24000–24199.
- [ ] Do not rerun or overwrite the existing M5 final outputs.
- [ ] Store the fixed 43-window replay result once and explain that development/final copies were identical by construction.
- [ ] Separate synthetic and M5 READMEs/commands.
- [ ] Add an empirical artifact snapshot/release after approval.

## Results and statistics

- [ ] Verify every final CSV has its expected columns and unique key `(scenario, variant, policy, train_seed, demand_seed)`.
- [ ] Verify no duplicate or missing seed-policy rows.
- [ ] Recompute summaries from frozen CSVs in a temporary directory and compare to committed summaries.
- [ ] Confirm paired comparisons use common demand seeds.
- [ ] Confirm RL confidence intervals use independent training-seed summaries and baselines use demand-seed uncertainty.
- [ ] Preserve the distinction between exact DP optimum, shock-ignoring DP reference, and fitted-model DP.
- [ ] Keep development, tuning, sensitivity, replay, and final results visibly separated.
- [ ] Do not modify historical result values or metadata.

## Models and artifacts

- [x] Available final RL best-model hashes match all 40 run summaries (30 synthetic + 10 M5).
- [ ] Add selected-model manifests including algorithm, scenario, train seed, timesteps, code commit, config hash, model hash, and VecNormalize hash.
- [ ] Verify model load and deterministic inference in the locked environment.
- [ ] Preserve `best_model` even when it is byte-identical to `final_model`; selection semantics matter.
- [ ] Keep full tuning runs in a checksummed archive/release if removed from the main checkout.
- [ ] Never overwrite trained model files during setup, tests, figure generation, or migration.

## Documentation and professor workflow

- [ ] Root README explains both experiments and the shared research question.
- [ ] Provide a 5–10 minute “install and test” path.
- [ ] Provide a “rebuild tables/figures from frozen CSVs” path that does not train or use final seeds.
- [ ] Provide separate synthetic and M5 reproduction commands with expected outputs and approximate runtimes.
- [ ] Label expensive tuning/training commands clearly.
- [ ] State CPU/GPU expectations and determinism limitations.
- [ ] State the empirical study's sales-as-demand, drift, serial-correlation, and mirror-provenance limitations.
- [ ] Link every headline result and figure to its source CSV.
- [ ] Explain archive contents and identify unsupported legacy scripts.
- [ ] Ensure all documented paths work from a fresh clone.

## Final acceptance

- [ ] Fresh clone installs successfully in the documented environment.
- [ ] Complete tests pass.
- [ ] Published artifacts pass the checksum manifest.
- [ ] Tables and figures regenerate from frozen inputs without changing them.
- [ ] Selected synthetic and M5 policies load and evaluate on non-final smoke seeds.
- [ ] Git status remains clean after verification.
- [ ] Frozen tags and historical result files are unchanged.
- [ ] User approves the final diff before any commit.
- [ ] User separately approves any push or release publication.
