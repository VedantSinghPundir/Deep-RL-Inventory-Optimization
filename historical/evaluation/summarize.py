"""
Turn evaluation CSVs into the report tables (markdown + CSV).

    python -m evaluation.summarize results/final/*.csv \
        --reference time_aware_base_stock \
        --dp-csv results/dp_reference.csv --out results/summary_final

Two kinds of uncertainty are kept apart, because they answer different questions:
  * demand-seed CI  : variation from which random demand days were used (paired across
                      policies, so only the difference is noisy);
  * training-seed CI: variation between independent RL training runs (needs >= 3 runs).
Deterministic baselines have no training randomness, so only the demand-seed CI applies.

The "conclusion" column follows the pre-declared rule (PREREG addendum): RL is called
better/worse than a reference only when the CI over TRAINING seeds (RL rows) excludes
zero; with fewer than 3 training seeds it falls back to the demand-seed CI and says so.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RL_POLICIES = ("ppo", "dqn")
DP_KIND = {"stationary": "stationary", "overdispersed": "overdispersed"}
FINAL_POLICY_IDS = {
    "time_aware_base_stock", "rf_v2", "dp_optimal",
    "dp_seasonal_ignoring_shock", "dp_fitted_model", "ppo", "dqn",
}
DISPLAY_NAME = {
    "time_aware_base_stock": "Time-aware base-stock",
    "rf_v2": "Random Forest (RF)",
    "dp_optimal": "Dynamic Programming (DP)",
    "dp_seasonal_ignoring_shock": "Dynamic Programming (shock-ignoring)",
    "dp_fitted_model": "Dynamic Programming (fitted model)",
    "ppo": "PPO",
    "dqn": "DQN",
}


def t_ci(x, level=0.95):
    x = np.asarray(x, dtype=float)
    n = len(x)
    m = x.mean()
    if n < 2:
        return m, np.nan, np.nan
    se = x.std(ddof=1) / np.sqrt(n)
    h = stats.t.ppf(0.5 + level / 2, n - 1) * se
    return m, m - h, m + h


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def policy_matrix(df, policy, metric="reward"):
    """DataFrame indexed by demand_seed, one column per training seed ('' for baselines)."""
    sub = df[df.policy == policy]
    return sub.pivot_table(index="demand_seed", columns="train_seed", values=metric,
                           aggfunc="mean", dropna=False)


def per_policy_summary(df, dp_exact):
    rows = []
    for pol in df.policy.unique():
        sub = df[df.policy == pol]
        is_rl = pol in RL_POLICIES
        if is_rl:
            per_seed = sub.groupby("train_seed")["reward"].mean()
            m, lo, hi = t_ci(per_seed.values)
            ci_note = f"over {len(per_seed)} training seeds"
            spread = f"{per_seed.min():.0f} to {per_seed.max():.0f}"
        else:
            m, lo, hi = t_ci(sub["reward"].values)
            ci_note = f"over {sub.demand_seed.nunique()} demand seeds"
            spread = ""
        gap = f"{100 * (dp_exact - m) / dp_exact:.2f}%" if dp_exact else ""
        rows.append([
            DISPLAY_NAME.get(pol, pol), f"{m:.1f}", f"[{lo:.1f}, {hi:.1f}]", ci_note, spread,
            f"{sub.profit.mean():.1f}", f"{sub.fill_rate.mean():.3f}",
            f"{sub.stockout_days.mean():.1f}", f"{sub.avg_inventory.mean():.1f}", gap,
        ])
    order = {p: i for i, p in enumerate(
        ["Dynamic Programming (DP)", "Dynamic Programming (shock-ignoring)",
         "Dynamic Programming (fitted model)", "Time-aware base-stock",
         "Random Forest (RF)", "PPO", "DQN"])}
    rows.sort(key=lambda r: order.get(r[0], 99))
    headers = ["policy", "mean reward", "95% CI", "CI basis", "range across train seeds",
               "profit", "fill rate", "stockout days", "avg inventory",
               "gap to DP optimum" if dp_exact else "gap to DP"]
    return md_table(headers, rows)


def paired_vs_reference(df, ref):
    ref_m = policy_matrix(df, ref, "reward")
    ref_vec = ref_m.iloc[:, 0]
    rows = []
    for pol in df.policy.unique():
        if pol == ref:
            continue
        m = policy_matrix(df, pol, "reward")
        diffs = m.sub(ref_vec, axis=0)           # demand_seed x train_seed
        per_demand = diffs.mean(axis=1)          # average over training seeds
        md, lo_d, hi_d = t_ci(per_demand.values)
        if pol in RL_POLICIES:
            per_train = diffs.mean(axis=0)
            mt, lo_t, hi_t = t_ci(per_train.values)
            ci_train = f"[{lo_t:.1f}, {hi_t:.1f}]" if len(per_train) >= 2 else "n/a"
            if len(per_train) >= 3:
                lo, hi, basis = lo_t, hi_t, "training seeds"
            else:
                lo, hi, basis = lo_d, hi_d, "demand seeds (<3 training seeds!)"
        else:
            ci_train, lo, hi, basis = "", lo_d, hi_d, "demand seeds"
        verdict = ("better" if lo > 0 else "worse" if hi < 0 else "no significant difference")
        rows.append([DISPLAY_NAME.get(pol, pol), f"{md:+.1f}", f"[{lo_d:.1f}, {hi_d:.1f}]", ci_train,
                     f"{verdict} ({basis})"])
    return md_table(["policy", f"mean reward minus {DISPLAY_NAME.get(ref, ref)}", "CI (demand seeds)",
                     "CI (training seeds)", "conclusion"], rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csvs", nargs="+")
    ap.add_argument("--reference", nargs="*", default=["time_aware_base_stock"])
    ap.add_argument("--dp-csv", default=None)
    ap.add_argument("--out", required=True, help="path prefix; writes <out>.md and <out>.csv")
    args = ap.parse_args()

    df = pd.concat([pd.read_csv(p, keep_default_na=False) for p in args.csvs], ignore_index=True)
    df = df[df["policy"].isin(FINAL_POLICY_IDS)].copy()
    df["train_seed"] = df["train_seed"].astype(str)

    dp_ref = None
    if args.dp_csv and Path(args.dp_csv).exists():
        dp_ref = pd.read_csv(args.dp_csv)

    md = ["# Evaluation summary", "",
          f"Sources: {', '.join(args.csvs)}", "",
          "Final paper scope: Time-aware base-stock, Random Forest (legacy data id `rf_v2`), "
          "Dynamic Programming, PPO, and DQN. Frozen source CSVs remain unfiltered.", ""]
    flat = []
    for (scenario, variant), g in df.groupby(["scenario", "variant"]):
        md += [f"## {scenario} ({variant})", ""]
        dp_exact = None
        if dp_ref is not None and scenario in DP_KIND and variant == "nominal":
            r = dp_ref[(dp_ref.kind == DP_KIND[scenario]) & (dp_ref.policy == "dp_optimal")]
            if len(r):
                dp_exact = float(r.exact_expected_reward.iloc[0])
                md += [f"Exact DP optimum (expected reward over the true demand law): {dp_exact:.1f}. "
                       "Sample means differ from it by sampling noise.", ""]
        md += [per_policy_summary(g, dp_exact), ""]
        for ref in args.reference:
            if ref in g.policy.unique():
                md += [f"### Paired difference against {DISPLAY_NAME.get(ref, ref)}", "",
                       paired_vs_reference(g, ref), ""]
        flat.append(g.groupby(["scenario", "variant", "policy", "train_seed"])[
            ["reward", "profit", "fill_rate", "stockout_days", "avg_inventory"]].mean().reset_index())

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    Path(str(out) + ".md").write_text("\n".join(md))
    pd.concat(flat).to_csv(str(out) + ".csv", index=False)
    print("\n".join(md))
    print(f"\nWrote {out}.md and {out}.csv")


if __name__ == "__main__":
    main()
