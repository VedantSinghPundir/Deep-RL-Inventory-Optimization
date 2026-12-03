# Artifact Provenance

## Original repositories

| Experiment | Original HEAD | Original branch | Frozen tags |
|---|---|---|---|
| Synthetic | `adf270ef0e536fdaa7fd67f6f3b3081cde1d04af` | `main` | `v0-audited` → `d213a843...`; `v1-frozen` → `3afc0a3a...` tag object, commit `169181f...` |
| Historical/M5 | `ad10d43edc2514b21140160b9d70403c85a559e2` | `extension/empirical-demand` | none |

The submission repository stores the original histories as refs:

- `refs/remotes/original-synthetic/main`
- `refs/remotes/original-historical/main`
- `refs/remotes/original-historical/extension-empirical-demand`
- original `v0-audited` and `v1-frozen` tags

No migration commit has been created. The original repositories remain separate and unchanged outside this submission workspace.

## Backup records

Before cleanup, verified Git bundles and complete working-tree archives were created outside the professor-facing repository under `_provenance_backups/2026-12-02/`. The archives include tracked, ignored, untracked, modified, and Git metadata files.

| Backup | SHA-256 |
|---|---|
| `synthetic-all-refs.bundle` | `661707fdef9f6b623669cfad103c193f864d96c007f5ab7c03d5b9982717bba1` |
| `historical-all-refs.bundle` | `40abc48470b9913f0b288a27db446b36eef0da51037f43f74d6ecd2dc777f504` |
| `synthetic-complete-working-tree.tar.gz` | `562066e70f803beb2b1fa9c7ae2c907f9fb14599948440d3fb430c8b2c2ba623` |
| `historical-complete-working-tree.tar.gz` | `059068ee36382163b076a52c8fce0868e7538bc28e2a3db05e8c0335286f65c1` |

Both bundles verified as complete histories. Archive inspection confirmed `.git/HEAD`, representative untracked files, ignored M5 final results, and ignored M5 checkpoints.

## Frozen result provenance

Synthetic final metadata records:

- commit `169181f9657c2c72e0ecc3724c5317ab5d5dff7c`;
- tag `v1-frozen`;
- clean working tree;
- config hash `52ed3bc5022d`;
- final seeds 4000–4199.

Historical final metadata records:

- commit `ad10d43edc2514b21140160b9d70403c85a559e2`;
- no tag;
- `git_dirty=true`;
- config hash `d510065f6ece`;
- nominal/sensitivity final seeds 24000–24199;
- replay window indexes 0–42.

The M5 provenance is a limitation. Cleanup did not edit its metadata, invent a frozen tag, or rerun the final seeds.

## Checkpoint verification

The submission includes:

- 30 synthetic selected RL checkpoints: PPO/DQN × three scenarios × five training seeds;
- 10 historical selected RL checkpoints: PPO/DQN × empirical scenario × five training seeds;
- matching `best_vecnormalize.pkl` files;
- training summaries and learning curves;
- DP and Random Forest artifacts.

All 40 `best_model.zip` SHA-256 values match the values recorded in their original `train_summary.json`. All matching VecNormalize files are present. A pre-migration manifest covered 2,054 result/model/figure/parameter files. The submission comparison checked 2,052 included artifacts with zero mismatches. The two intentionally excluded alternatives—`fig_final_results_vs_best.{png,pdf}`—are preserved in the external research archive.

## Artifact policy

- Existing result CSV/JSON/Markdown, model, normalization, fitted-parameter, and published figure files are immutable research evidence.
- `FILE_MANIFEST.sha256` covers the professor-facing repository except the manifest itself, Git internals, the isolated environment, and temporary verification outputs.
- Regeneration commands must write to a new directory.
- Full run directories are retained to avoid losing tuning/checkpoint evidence.
- Raw M5 data is not included.

