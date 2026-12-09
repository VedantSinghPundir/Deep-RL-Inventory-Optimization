# Final Repository Checklist

## Completed

- [x] Verified Git bundles created for both original repositories.
- [x] Complete working-tree archives created, including ignored/untracked/modified files.
- [x] Original repository states recorded.
- [x] Original repositories left unmodified.
- [x] Submission built in a separate workspace.
- [x] `v0-audited` and `v1-frozen` preserved at original object IDs.
- [x] Historical Git lineage preserved as submission refs.
- [x] Synthetic and historical implementations remain independent.
- [x] No shared-package refactor or broad import rewrite performed.
- [x] All protected submission artifacts compared with zero checksum mismatches.
- [x] All 30 synthetic and 10 historical selected checkpoints retained.
- [x] Matching VecNormalize files retained.
- [x] M5 ignored results/models made available in the submission copy.
- [x] Raw M5 data excluded.
- [x] Generated caches excluded from submission copy only.
- [x] Relevant legacy/temporary files preserved externally, not deleted.
- [x] Missing matplotlib dependency declared.
- [x] Original and verification environments documented separately.
- [x] Original submission verification passed: 36 synthetic tests and 46 historical tests.
- [x] Initial synthetic test-harness error documented and corrected without scientific changes.
- [x] All 40 selected models loaded and evaluated deterministically on smoke seed 9000.
- [x] Empirical final-seed and overwrite protection added and tested without final evaluation.
- [x] Main tables reconstructed from frozen CSVs and matched.
- [x] Figures regenerated to temporary directories without overwriting originals.
- [x] M5 dirty/untagged final provenance disclosed accurately.
- [x] Top-level and experiment-specific READMEs created.
- [x] Artifact, data, configuration, and reproducibility documentation created.
- [x] No training, final evaluation, commit, push, release, or publication performed.

## Final acceptance checks

- [x] Manifest generated exclusively from the Git index with portable relative paths.
- [x] Manifest excludes its own checksum, Git internals, environments, verification outputs, caches, raw M5 data, and ignored temporary files.
- [x] Every manifest entry and the complete indexed file set verified after final staging.
- [x] All retained experimental artifacts rechecked against the pre-cleanup checksums.
- [x] Required historical results, selected checkpoints, normalization states, baseline models, and fitted parameters confirmed in the Git index.
- [x] Individual-file and total staged sizes checked against current GitHub limits.
- [x] Fresh-checkout-equivalent installation, tests, and table reconstruction completed using only indexed files.
- [x] Final staged diff and exclusion list reviewed.
- [x] Original repository histories and frozen tag object IDs reconfirmed.

## Five-method final scope (2026-12-03)

- [x] Professor-facing scope limited to time-aware base-stock, Random Forest, Dynamic Programming, PPO, and DQN.
- [x] Standalone static base-stock and RF-V1 implementations, registrations, tuning paths, launchers, and exclusive tests removed.
- [x] Existing RF-V2 serialized implementation exposed publicly as Random Forest while retaining internal `rf_v2` artifact identifiers.
- [x] Final and development summaries regenerated only from existing CSV records and filtered to the five retained methods.
- [x] Professor-facing figures regenerated only from existing result and learning-curve files.
- [x] Frozen raw CSVs, metadata, selected checkpoints, normalization states, DP tables, and Random Forest models have zero working-tree differences.
- [x] Final-scope suites passed: synthetic `32 passed` (two unchanged Gymnasium warnings); historical `42 passed`.
- [x] Public `time_aware rf dp` evaluation commands passed on non-reserved development seeds in both studies.
- [x] No training or reserved final evaluation was run.

## Acceptance evidence (2026-12-03)

- Git index: 2,223 files. Manifest: 2,222 entries; `FILE_MANIFEST.sha256` deliberately excludes itself.
- Manifest paths: repository-relative POSIX paths; zero absolute, backslash, parent-traversal, environment, cache, Git-internal, or verification-output entries.
- Ignored working directories: `.venv/` and `_verification_outputs/`; neither is staged.
- Protected artifacts: 2,052 retained files matched the pre-cleanup SHA-256 inventory with zero mismatches. The only two non-retained files are the already documented and privately archived `fig_final_results_vs_best.{png,pdf}` alternatives.
- Historical Git contents: 50 result files; 10 selected `best_model.zip` checkpoints and 10 matching `best_vecnormalize.pkl` states; 10 final checkpoints and 10 final normalization states; two baseline model binaries; six active, selection, and fitted-parameter JSON files.
- Synthetic Git contents: 30 selected checkpoints and 30 matching normalization states.
- Staged working-tree size: approximately 344 MiB. Largest file: `synthetic/models/rf_v2/rf_v2_seasonal_shock.joblib`, 25,848,545 bytes (24.65 MiB). No file exceeds 25, 50, or 100 MiB.
- Current GitHub limits checked against the official [repository limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits) and [large-file guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github): the staged tree is below the 100 MiB per-file and 2 GiB per-push hard limits. Use a Git command-line push, not browser upload. Git LFS or a release is optional for clone-size optimization, not required for acceptance.
- Fresh-checkout-equivalent source: the current staged index exported 2,223 files with zero `.git`, `.venv`, `_verification_outputs`, cache, or bytecode paths.
- Fresh installation: Python 3.12.10 virtual environment created inside the isolated export; both declared requirements files installed successfully without using the submission environment.
- Current final-scope tests: synthetic `32 passed, 2 warnings`; historical `42 passed`.
- Fresh table reconstruction: synthetic and historical Markdown and CSV summaries matched the frozen published files after newline normalization.
- Staged review: 91 scoped path changes are staged on `main`; `git diff --cached --check` reports no whitespace errors.
- Submission refs retained: synthetic `adf270ef0e536fdaa7fd67f6f3b3081cde1d04af`; historical main `0dde61ac4a785ae2aff24db950808827addb6fbb`; historical extension `ad10d43edc2514b21140160b9d70403c85a559e2`.
- Frozen tag objects retained: `v0-audited` `d213a8437b0dff74e85b74e75142e2d457e9fe58` (peeled commit `a725ea708aa7550078989bcf6c28e42edbb74c9a`); `v1-frozen` `3afc0a3af9e01af45424e08198b2e6d1e37ed5c2` (peeled commit `169181f9657c2c72e0ecc3724c5317ab5d5dff7c`).
- Original repository HEADs and recorded dirty working-tree states remain unchanged.
- External provenance backups and research archives remain outside the submission repository and are private recovery material.

## Pending user action/approval

- [ ] Review the professor-facing working tree and reports.
- [x] Authoritative six-page IEEE paper and post-hoc analysis integrated under `paper/`.
- [x] Keep external backup/archive directories private and recoverable; do not include them in the academic submission.
- [ ] Approve or reject the five-method scope commit.
- [ ] Separately approve any push or artifact release.

## Final pre-commit gate

- [x] Re-ran `python tools/generate_manifest.py --check`; 2,222 entries verified.
- [x] Reviewed the staged diff for code, documentation, result-summary, figure, and deletion scope.
- [x] Confirmed no `.venv`, `_verification_outputs`, raw M5 files, or caches are staged.
- [x] Confirmed frozen raw result, metadata, checkpoint, normalization, DP, and RF artifact paths show no modifications.
- [x] Confirmed the original tag and preserved-history object IDs again.

