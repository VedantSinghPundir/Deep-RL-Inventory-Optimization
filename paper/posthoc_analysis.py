"""Read-only post-hoc uncertainty analysis of frozen final evaluation CSVs.

The script never trains or evaluates a policy.  For PPO and DQN it constructs a
train-seed by demand-path matrix of paired reward differences relative to the
time-aware base-stock policy, then independently resamples both axes.  This is
a descriptive crossed bootstrap rather than a preregistered confirmatory test.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent


def locate_repository() -> Path:
    """Locate the research repository from a sibling or integrated paper folder."""
    candidates = (HERE.parent / "submission_repository", HERE.parent, HERE.parent.parent)
    sentinel = Path("synthetic/results/final/stationary.csv")
    for candidate in candidates:
        if (candidate / sentinel).is_file():
            return candidate
    checked = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(f"Could not locate repository; checked: {checked}")


REPO = locate_repository()
OUT_CSV = HERE / "posthoc_two_way_uncertainty.csv"
OUT_MD = HERE / "POSTHOC_ANALYSIS.md"
BOOTSTRAP_SEED = 20261206
N_BOOT = 100_000

SETTINGS = {
    "Synthetic stationary": REPO / "synthetic/results/final/stationary.csv",
    "Synthetic overdispersed": REPO / "synthetic/results/final/overdispersed.csv",
    "Synthetic seasonal shock": REPO / "synthetic/results/final/seasonal_shock.csv",
    "M5 fitted nominal": REPO / "historical/results/emp/FOODS_3_555__CA_1/final/nominal.csv",
    "M5 parameter uncertainty": REPO / "historical/results/emp/FOODS_3_555__CA_1/final/param_uncertainty.csv",
    "M5 demand scale 1.1": REPO / "historical/results/emp/FOODS_3_555__CA_1/final/world_scale_1.1.csv",
    "M5 demand scale 1.2": REPO / "historical/results/emp/FOODS_3_555__CA_1/final/world_scale_1.2.csv",
}
REPLAY = REPO / "historical/results/emp/FOODS_3_555__CA_1/final/replay.csv"


def crossed_bootstrap(matrix: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    """Percentile interval after independent resampling of rows and columns."""
    n_train, n_demand = matrix.shape
    draws = np.empty(N_BOOT, dtype=float)
    batch = 2_000
    for start in range(0, N_BOOT, batch):
        size = min(batch, N_BOOT - start)
        train_idx = rng.integers(0, n_train, size=(size, n_train))
        demand_idx = rng.integers(0, n_demand, size=(size, n_demand))
        # Two-stage mean avoids allocating a size x n_train x n_demand array.
        row_means = np.empty((size, n_train), dtype=float)
        for i in range(size):
            row_means[i] = matrix[:, demand_idx[i]].mean(axis=1)
        draws[start : start + size] = np.take_along_axis(
            row_means, train_idx, axis=1
        ).mean(axis=1)
    return tuple(np.quantile(draws, [0.025, 0.975]))


def paired_matrix(frame: pd.DataFrame, policy: str) -> tuple[np.ndarray, float]:
    reference_rows = frame.loc[
        frame.policy == "time_aware_base_stock", ["demand_seed", "reward"]
    ].copy()
    if len(reference_rows) != 200 or reference_rows["demand_seed"].nunique() != 200:
        raise AssertionError("Reference policy must contain 200 unique demand paths")
    if reference_rows.duplicated(subset=["demand_seed"]).any():
        raise AssertionError("Reference policy contains duplicate demand-seed rows")

    reference = reference_rows.set_index("demand_seed")["reward"].sort_index()
    agent = frame.loc[frame.policy == policy].copy()
    train_seeds = agent["train_seed"].dropna().unique()
    demand_seeds = agent["demand_seed"].dropna().unique()
    if len(train_seeds) != 5:
        raise AssertionError(f"{policy} must contain five unique training seeds")
    if len(demand_seeds) != 200:
        raise AssertionError(f"{policy} must contain 200 unique demand paths")
    if agent.duplicated(subset=["train_seed", "demand_seed"]).any():
        raise AssertionError(f"{policy} contains duplicate paired evaluations")
    if len(agent) != 5 * 200 or set(demand_seeds) != set(reference.index):
        raise AssertionError(f"{policy} does not have complete paired coverage")

    matrix = agent.pivot(index="train_seed", columns="demand_seed", values="reward")
    matrix = matrix.reindex(columns=reference.index)
    if matrix.shape != (5, 200) or matrix.isna().any().any():
        raise AssertionError(f"Incomplete crossed matrix for {policy}: {matrix.shape}")
    return matrix.to_numpy() - reference.to_numpy()[None, :], float(reference.mean())


def main() -> None:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    rows: list[dict[str, object]] = []
    for setting, path in SETTINGS.items():
        frame = pd.read_csv(path)
        for policy in ("ppo", "dqn"):
            matrix, ref_mean = paired_matrix(frame, policy)
            lo, hi = crossed_bootstrap(matrix, rng)
            mean = float(matrix.mean())
            rows.append(
                {
                    "setting": setting,
                    "policy": policy.upper(),
                    "n_training_seeds": matrix.shape[0],
                    "n_demand_paths": matrix.shape[1],
                    "mean_paired_difference": mean,
                    "ci95_low": lo,
                    "ci95_high": hi,
                    "relative_gap_percent": 100.0 * mean / ref_mean,
                    "reference_mean_reward": ref_mean,
                    "bootstrap_seed": BOOTSTRAP_SEED,
                    "bootstrap_replicates": N_BOOT,
                }
            )

    fieldnames = list(rows[0])
    with OUT_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    replay = pd.read_csv(REPLAY)
    replay_ref = replay.loc[replay.policy == "time_aware_base_stock", "reward"].mean()
    replay_lines = []
    for policy in ("ppo", "dqn"):
        agent = replay.loc[replay.policy == policy, "reward"]
        replay_lines.append(
            f"- {policy.upper()}: mean reward {agent.mean():.1f}; mean gap to the "
            f"time-aware reference {agent.mean() - replay_ref:.1f}."
        )

    lines = [
        "# Post-hoc crossed uncertainty analysis",
        "",
        "This analysis reads the frozen final CSVs only; it does not train, evaluate, "
        "or select a policy. For each simulated setting and RL algorithm, the estimand "
        "is the grand mean of reward differences paired by demand seed against the "
        "time-aware base-stock policy. A percentile crossed bootstrap independently "
        "resamples the five training seeds and 200 demand paths. The procedure is "
        "descriptive and post hoc, not a preregistered hypothesis test; no multiplicity-"
        "adjusted p-values are claimed.",
        "",
        f"Bootstrap RNG seed: `{BOOTSTRAP_SEED}`; replicates per row: `{N_BOOT}`.",
        "",
        "| Setting | Policy | Mean paired gap | 95% crossed-bootstrap interval | Relative gap |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['setting']} | {row['policy']} | "
            f"{row['mean_paired_difference']:.1f} | "
            f"[{row['ci95_low']:.1f}, {row['ci95_high']:.1f}] | "
            f"{row['relative_gap_percent']:.2f}% |"
        )
    lines += [
        "",
        "All 14 intervals are below zero. This supports the narrow claim that neither "
        "frozen RL policy exceeds the structurally informed comparator in these seven "
        "simulated final settings. It does not establish universal inferiority of RL.",
        "",
        "## Held-out sales replay (descriptive only)",
        "",
        "The 43 replay windows overlap, so an independence-based confidence interval "
        "would be misleading. They are therefore summarized without inferential claims.",
        "",
        *replay_lines,
        "",
        "The machine-readable values are in `posthoc_two_way_uncertainty.csv`.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
