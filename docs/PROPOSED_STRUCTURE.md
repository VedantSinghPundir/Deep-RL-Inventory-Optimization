# Proposed Repository Structure

## Design goals

The final repository should present one project with two experiments, one shared implementation, immutable published artifacts, and explicit provenance. The structure below changes organization only; it does not change rewards, dynamics, algorithms, hyperparameters, seed protocols, or historical numerical results.

```text
inventory-rl/
├── README.md
├── pyproject.toml
├── requirements.txt
├── requirements.lock.txt
├── LICENSE
├── CITATION.cff
├── src/
│   └── inventory_rl/
│       ├── common/
│       ├── config.py
│       ├── environments/
│       │   ├── inventory.py
│       │   ├── synthetic_demand.py
│       │   ├── empirical_demand.py
│       │   ├── observations.py
│       │   └── wrappers.py
│       ├── baselines/
│       ├── training/
│       └── evaluation/
├── experiments/
│   ├── synthetic/
│   │   ├── README.md
│   │   ├── protocol/
│   │   ├── scripts/
│   │   ├── results/
│   │   │   ├── development/
│   │   │   ├── tuning/
│   │   │   └── final/
│   │   └── figures/
│   └── m5/
│       ├── README.md
│       ├── protocol/
│       ├── analysis/
│       ├── scripts/
│       ├── data/
│       │   ├── README.md
│       │   └── processed/
│       ├── results/
│       │   ├── development/
│       │   └── final/
│       └── figures/
├── artifacts/
│   ├── MANIFEST.sha256
│   ├── synthetic/
│   │   ├── selected_checkpoints/
│   │   ├── dp/
│   │   └── random_forest/
│   └── m5/
│       ├── selected_checkpoints/
│       ├── dp/
│       └── random_forest/
├── tests/
│   ├── shared/
│   ├── synthetic/
│   └── m5/
├── docs/
│   ├── reproducibility.md
│   ├── artifact_provenance.md
│   ├── data_provenance.md
│   └── archived_decisions/
└── archive/
    ├── README.md
    ├── legacy_scripts/
    ├── exploratory_outputs/
    └── repository_bundles/
```

## Why this boundary is appropriate

`src/inventory_rl/` contains components genuinely shared by both studies: the inventory transition, reward, observation layout, seed guards, PPO/DQN implementation, evaluation metrics, summary statistics, and policy interfaces. Scenario-specific demand generation remains in separate modules inside the package so the empirical period-seven behavior is visible rather than hidden in conditionals.

`experiments/synthetic/` and `experiments/m5/` own their protocols, entry-point scripts, results, figures, and experiment-specific narrative. A professor can understand either study without reading the other, while shared code is not duplicated.

`artifacts/` holds only the selected policies and model-based artifacts needed to evaluate published results. Large tuning/checkpoint directories belong in a checksummed release or provenance bundle, not mixed with source. Nothing is discarded until selected artifacts and hashes are verified.

## Canonical source choice

Use `RL_Project_Implementation_GPT` as the canonical Git repository because it contains the original remote, complete history, and frozen tags. Import the M5 repository's three-commit lineage without squashing it, then consolidate on a new branch. Before import, create a signed or annotated tag for the observed M5 commit and a manifest for every ignored result/model file. Do not move `v0-audited` or `v1-frozen`.

For shared modules, start from the M5 empirical-capable versions only where the diff is additive and synthetic behavior is covered by tests. The 42 hash-identical shared files can be moved once. The 14 differing files require file-by-file review:

- `configs/experiment.py`
- `environment/demand_generator.py`
- `environment/inventory_env.py`
- `baselines/dp_optimal.py`
- `baselines/rf_v2.py`
- `baselines/time_aware_base_stock.py`
- `training/train_rl.py`
- `training/tune_rl.py`
- `evaluation/evaluate_policies.py`
- `evaluation/fast_sim.py`
- `evaluation/policies.py`
- `evaluation/tune_baselines.py`
- `evaluation/make_figures.py`
- `README.md`

Figure code and README content should be separated by experiment rather than merged mechanically.

## Import and path impact

Package imports change from top-level modules such as:

```python
from environment.inventory_env import InventoryEnv
from configs import experiment as cfg
from evaluation.metrics import EpisodeAccumulator
```

to installed-package imports:

```python
from inventory_rl.environments.inventory import InventoryEnv
from inventory_rl import config as cfg
from inventory_rl.evaluation.metrics import EpisodeAccumulator
```

All shell commands should use module entry points from an installed editable package, for example `python -m inventory_rl.training.train_rl`. Experiment scripts should derive paths from the repository root or accept explicit CLI paths; they should not depend on the caller's current directory.

Metadata compatibility requires care. Moving `config.py` must not change the uppercase values included in `config_hash()`. Published metadata retains the original hashes; new reorganized runs may have a new code commit but should produce the same protocol hash if values are unchanged.

## Reproducibility tiers

The final README should distinguish three tiers:

1. **Inspect published results (seconds):** read frozen CSVs, summaries, manifests, and figures; no models required.
2. **Verify/evaluate selected policies (minutes):** install locked dependencies, verify hashes, and evaluate selected checkpoints on development or non-reserved smoke seeds. Never overwrite frozen final outputs.
3. **Retrain from scratch (hours):** regenerate baseline models, tune PPO/DQN, and train five seeds. These commands are documented but never part of the default test or assessment path.

## Dependency structure

Create a portable project definition with Python version bounds and extras:

- core: NumPy, SciPy, pandas, scikit-learn, joblib, Gymnasium;
- RL: Stable-Baselines3 and PyTorch;
- plots: matplotlib;
- test: pytest.

Regenerate the lock in a clean CPU environment. Do not hand-delete transitive packages from the existing lock. Record platform, Python version, resolver command, and lock hash.

## Result and model preservation

- Copy final CSV/JSON/Markdown/figures byte-for-byte, verify before and after with SHA-256, and mark them read-only by convention.
- Preserve each selected `best_model.zip`, matching `best_vecnormalize.pkl`, `train_summary.json`, and evaluation curve.
- Store both the original recorded hash and the consolidated artifact hash in `MANIFEST.sha256`/`artifact_provenance.md`.
- Do not rename files inside Stable-Baselines3 ZIPs or rewrite JSON formatting during migration.
- Keep the existing dirty/untagged M5 metadata unchanged; add an external provenance note rather than editing historical metadata.

## Git history and tags

The consolidation must be performed on a new branch after approval. Required safeguards:

- export `git bundle` backups of both repositories;
- record `git show-ref --head --tags --branches` for both;
- retain `v0-audited` and `v1-frozen` at their current object IDs;
- attach the M5 lineage without squash/rebase;
- create new tags only for the consolidation or artifact snapshot, never reuse old names;
- use `git mv` for tracked file relocations where possible;
- make no commit or push until the user reviews the staged migration.

## Reproducibility effect

The proposed structure reduces accidental cross-use of scripts and makes fresh-clone reproduction possible. The principal risk is path/import breakage, not scientific change. Mitigate it with import smoke tests, all unit tests, fixed-demand transition equivalence tests, old-versus-new evaluation on non-final seeds, and file-hash verification. Frozen final outputs are never regenerated as part of migration validation.

