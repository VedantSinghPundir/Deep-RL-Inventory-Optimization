# Cleanup Report

Date completed: 2026-12-03  
Status: original cleanup committed locally; current five-method scope update staged but
uncommitted; no push or publication performed.

## Scope followed

The cleanup was conservative. It created one submission workspace with `synthetic/`, `historical/`, `docs/`, and `paper/` while leaving the implementations independently executable. No shared Python package, algorithm refactor, reward change, inventory-dynamics change, methodology change, result rewrite, retraining, or final-seed evaluation was performed.

## Backup gate

Before submission-copy modification:

- created and verified complete Git bundles for both repositories;
- created full working-tree archives including `.git`, ignored, untracked, modified, and tracked files;
- recorded commits, branches, tags, remotes, status, diffs, untracked files, and ignored-file counts;
- created a pre-migration SHA-256 manifest for 2,054 experimental artifact files;
- copied relevant legacy artifacts into `_research_archive/` outside the professor-facing repository.

Backup paths and hashes are recorded in `docs/ARTIFACT_PROVENANCE.md`.

## Source-to-submission mapping

| Original | Submission | Treatment |
|---|---|---|
| `RL_Project_Implementation_GPT/` | `synthetic/` | Copied with internal organization preserved |
| `extension_run/extension/` | `historical/` | Copied with internal organization preserved, including ignored M5 evidence |
| Four phase-one audit documents | `docs/` | Retained as planning/audit record |
| Original Git histories | submission Git refs | Imported from verified bundles without committing migration |
| Original frozen tags | submission tags | Preserved at original object IDs |

The originals were not moved or edited.

## Retained evidence

- all synthetic and M5 final evaluation CSVs and metadata;
- development, ablation, sensitivity, replay, and tuning results;
- selected configuration JSON;
- all 30 synthetic and 10 M5 selected best checkpoints;
- matching VecNormalize states, summaries, and learning curves;
- full run directories;
- DP tables and Random Forest models;
- M5 selection and four fitted parameter files;
- original protocol, audit, decision, model-analysis, and runbook documents;
- published synthetic and empirical figures.

Protected-artifact comparison: 2,052 submission files checked against the pre-migration manifest, zero mismatches.

Current submission manifest: 2,222 indexed file entries. A full verification pass reported zero
missing or changed entries. The manifest excludes itself to avoid a circular checksum.

## Excluded from professor-facing copy but preserved externally

| Item | Reason | Preservation location |
|---|---|---|
| Synthetic `archive/` logs, code dumps, and one-off launchers | Existing research archive, not required for assessment | `_research_archive/synthetic/existing_archive/` and complete backup |
| `extension_empirical_demand.zip` | Redundant transport archive containing a nested `.git` repository | `_research_archive/synthetic/` and complete backup |
| `make_figures_leave.py`, `make_figures_old_version.py` | Untracked alternative/superseded figure scripts, not called by canonical pipeline | `_research_archive/synthetic/` and complete backup |
| `fig_final_results_vs_best.{png,pdf}` | Untracked alternative render, not the published canonical figure | `_research_archive/synthetic/` and complete backup |
| M5 `make_figures_extension.py` | Exact duplicate of current `make_figures.py` | `_research_archive/historical/` and complete backup |
| M5 logs and `emp_rl.log` | Temporary run logs; structured summaries/checkpoints retained | `_research_archive/historical/` and complete backup |
| `__pycache__`, `.pytest_cache`, `.pyc` | Generated interpreter/test caches | Removed only from submission copy; present in complete backups/originals as applicable |

No original research file was permanently deleted.

## Modified submission files

| File | Change | Scientific effect |
|---|---|---|
| `README.md` | New professor-facing guide | Documentation only |
| `synthetic/README.md` | Added submission context | Documentation only |
| `historical/README.md` | Replaced copied synthetic overview with M5-specific guide; original copied to `docs/original_protocols/` | Documentation only |
| Both `requirements.txt` | Added missing `matplotlib>=3.8` declaration | Dependency declaration only |
| `synthetic/tests/test_demand_integration.py` | Replaced invalid fixture-style helper with pytest parameterization | Test collection only |
| `historical/common/seeds.py` | Added empirical final range to non-final-use guard | Prospective protection only |
| `historical/evaluation/evaluate_policies.py` | Added empirical final-mode, clean-tag, and overwrite guards | Prospective protection only; no final evaluation run |
| `historical/scripts/emp_40_evaluate.sh` | Passes `--final` only for `STAGE=final` | Prospective protection only |
| `historical/tests/test_empirical_final_protection.py` | Added three refusal-path tests | Tests only |
| `.gitignore` | Ignores isolated environment and temporary verification outputs | Repository hygiene only |
| `docs/*.md`, reports, checklist | Added provenance and reproduction documentation | Documentation only |

For the current five-method update, frozen raw results, metadata, models, normalization states,
and fitted parameters remain unchanged. Derived summaries and professor-facing figures were
regenerated from existing data to show only the approved methods.

## Git state

The submission repository contains the original histories as refs and preserves `v0-audited`
and `v1-frozen`. The current scope changes are staged on `main` pending approval. No remote push,
release, training, or reserved final evaluation occurred.

