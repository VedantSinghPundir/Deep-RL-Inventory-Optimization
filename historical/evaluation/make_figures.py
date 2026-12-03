"""
Figures for the report and the slides.

    python -m evaluation.make_figures --which final ablation          # needs only results/
    python -m evaluation.make_figures --which learning behavior       # needs runs/ (on Narnia)
    python -m evaluation.make_figures                                 # everything it can

Writes PNG (and PDF) files into figures/. Nothing here trains, tunes or touches the
final-test seeds for anything except plotting the already-written final CSVs.

Design: classical baselines are gray, PPO is blue, DQN is orange (slots 1 and 2 of the
validated categorical palette), values are labelled directly, and every uncertainty bar
says what it is over (200 demand seeds for baselines, 5 training seeds for RL).
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK = "#0b0b0b"
INK2 = "#52514e"
GRID = "#e3e2de"
C_PPO = "#2a78d6"
C_DQN = "#eb6834"
# One distinct hue per fixed policy (none of them blue or orange, which belong to PPO / DQN).
C_BASE = {"time_aware_base_stock": "#7a4cc2", "rf_v2": "#c23b8a", "dp": "#0b0b0b"}

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
        8: 2.306, 9: 2.262}   # two-sided 95% t critical values by degrees of freedom

SCEN_TITLE = {"stationary": "Stationary demand", "overdispersed": "Overdispersed demand",
              "seasonal_shock": "Seasonal + shock demand", "empirical": "Empirical demand (M5)"}


def _style():
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
        "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.axisbelow": True, "legend.frameon": False,
    })


def _save(fig, out_dir, name):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(out_dir / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {out_dir / name}.png")


def _t_ci(values):
    v = np.asarray(values, dtype=float)
    n = len(v)
    if n < 2:
        return float(v.mean()), 0.0
    return float(v.mean()), T975[min(n - 1, 9)] * float(v.std(ddof=1)) / np.sqrt(n)


def _is_rl(df, pol):
    return df.loc[df.policy == pol, "train_seed"].notna().any()


def paired_diff(df, pol, ref):
    """Mean of (pol - ref) on identical demand seeds, with a 95% interval.
    Baselines: interval over demand seeds. RL: interval over training seeds."""
    refs = df[df.policy == ref].set_index("demand_seed").reward
    d = df[df.policy == pol]
    if _is_rl(df, pol):
        per_seed = [(g.set_index("demand_seed").reward - refs.reindex(g.demand_seed.values)).mean()
                    for _, g in d.groupby("train_seed")]
        return _t_ci(per_seed)
    x = d.set_index("demand_seed").reward - refs
    return float(x.mean()), 1.96 * float(x.std(ddof=1)) / np.sqrt(len(x))


def seed_means(df, pol):
    d = df[df.policy == pol]
    if _is_rl(df, pol):
        return d.groupby("train_seed").reward.mean().values
    return np.array([d.reward.mean()])


# ---------------------------------------------------------------------------
# Figure 1: final-test results, paired against the time-aware base-stock
# ---------------------------------------------------------------------------
def fig_final(results_dir, out_dir, ref="time_aware_base_stock"):
    """ref: policy whose reward is the zero line (the time-aware base-stock by default)."""
    _style()
    ref_name = "time-aware base-stock"
    scen = [s for s in ("stationary", "overdispersed", "seasonal_shock")
            if (Path(results_dir) / "final" / f"{s}.csv").exists()]
    if not scen:
        print("final: no results/final/*.csv found, skipped")
        return
    fig, axes = plt.subplots(1, len(scen), figsize=(4.2 * len(scen), 3.6), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, sc in zip(axes, scen):
        df = pd.read_csv(Path(results_dir) / "final" / f"{sc}.csv")
        dp = [p for p in df.policy.unique() if p.startswith("dp")][0]
        rows = [(dp, "Exact DP *", C_BASE["dp"]),
                ("rf_v2", "Random Forest", C_BASE["rf_v2"]),
                ("ppo", "PPO", C_PPO), ("dqn", "DQN", C_DQN)]
        for i, (pol, label, color) in enumerate(rows):
            m, h = paired_diff(df, pol, ref)
            y = len(rows) - 1 - i
            ax.errorbar(m, y, xerr=h, fmt="o", color=color, ecolor=color, elinewidth=1.6,
                        capsize=3, markersize=7, markeredgecolor="white", markeredgewidth=1.2)
            ax.annotate(f"{m:+.0f}", (m, y), textcoords="offset points", xytext=(0, 9),
                        ha="center", fontsize=9, color=INK,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
            if sc == scen[0]:
                pass
        ax.axvline(0, color=INK2, lw=1)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r[1] for r in rows][::-1])
        ax.set_title(SCEN_TITLE[sc], fontsize=11, color=INK, loc="left")
        ax.set_xlabel(f"Reward minus {ref_name.replace(' base-stock', '')}")
        ax.grid(axis="y", visible=False)
        ax.set_ylim(-0.6, len(rows) - 0.35)   # headroom so the top label clears the title
        lo, hi = ax.get_xlim()
        pad = 0.08 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
    fig.text(0.01, -0.04,
             "Final test, 200 unseen demand seeds, run once. Bars: 95% interval, over demand seeds for "
             "baselines and over 5 training seeds for PPO and DQN. Zero line = " + ref_name + "; higher is better.\n"
             "* On seasonal+shock the DP ignores the hidden shock, so it is a reference, not an upper bound. ",
             fontsize=8.5, color=INK2, ha="left", va="top")
    fig.tight_layout()
    _save(fig, out_dir, "fig_final_results")


# ---------------------------------------------------------------------------
# Figure 2: ablations on seasonal+shock (development seeds)
# ---------------------------------------------------------------------------
def fig_ablation(results_dir, out_dir):
    _style()
    dev = Path(results_dir) / "dev"
    panels = [
        ("Nominal shock", dev / "seasonal_shock_all.csv",
         {"No demand history": dev / "ablation_abl_no_lags.csv",
          "No time features": dev / "ablation_abl_no_time.csv",
          "Gamma 0.9": dev / "ablation_abl_gamma0.9.csv"}),
        ("Large shock (24)", dev / "seasonal_shock_shock24.csv",
         {"No demand history": dev / "abl_stress_abl_no_lags_size24.csv",
          "No time features": dev / "abl_stress_abl_no_time_size24.csv"}),
        ("Shock on day 80", dev / "seasonal_shock_start80.csv",
         {"No demand history": dev / "abl_stress_abl_no_lags_start80.csv",
          "No time features": dev / "abl_stress_abl_no_time_start80.csv"}),
    ]
    panels = [p for p in panels if p[1].exists()]
    if not panels:
        print("ablation: no dev CSVs found, skipped")
        return
    fig, axes = plt.subplots(1, len(panels), figsize=(4.4 * len(panels), 3.8))
    axes = np.atleast_1d(axes)
    for ax, (title, full_path, abl) in zip(axes, panels):
        full = pd.read_csv(full_path)
        variants = [("Full model", full)] + [(k, pd.read_csv(v)) for k, v in abl.items() if v.exists()]
        for j, (name, df) in enumerate(variants):
            for pol, color, off in (("ppo", C_PPO, -0.12), ("dqn", C_DQN, 0.12)):
                if not (df.policy == pol).any():
                    continue
                m, h = _t_ci(seed_means(df, pol))
                ax.errorbar(j + off, m, yerr=h, fmt="o", color=color, ecolor=color,
                            elinewidth=1.6, capsize=3, markersize=7,
                            markeredgecolor="white", markeredgewidth=1.2)
        # reference lines are named in the figure legend; printing their values on the plot
        # collides with the data points when two references are nearly equal (day-80 panel)
        ax.axhline(seed_means(full, "time_aware_base_stock")[0], color=C_BASE["time_aware_base_stock"],
                   lw=1.6, ls="--", zorder=1)
        ax.set_xticks(range(len(variants)))
        ax.set_xticklabels([_wrap_label(v[0]) for v in variants], fontsize=8.5)
        ax.set_xlim(-0.6, len(variants) - 0.4)
        ax.set_title(title, fontsize=11, color=INK, loc="left")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Mean 90-day reward")
    handles = [plt.Line2D([], [], marker="o", color=C_PPO, lw=0, markersize=7, label="PPO"),
               plt.Line2D([], [], marker="o", color=C_DQN, lw=0, markersize=7, label="DQN"),
               plt.Line2D([], [], color=C_BASE["time_aware_base_stock"], lw=1.6, ls="--",
                          label="Time-aware base-stock")]
    fig.legend(handles=handles, loc="upper right", ncol=3, fontsize=9, bbox_to_anchor=(1.0, 1.05))
    fig.text(0.01, -0.03,
             "Seasonal+shock, development seeds (not the final test). Bars: 95% interval over training seeds "
             "(5 for the full model, 3 for ablations).\nAblated models reuse the full model's tuned settings.",
             fontsize=8.5, color=INK2, ha="left", va="top")
    fig.tight_layout()
    _save(fig, out_dir, "fig_ablations")


# ---------------------------------------------------------------------------
# Figure 3: learning curves (needs runs/ from training)
# ---------------------------------------------------------------------------
def _wrap_label(text, width=10):
    """Wrap an x tick label into short lines so neighbouring labels do not touch."""
    import textwrap
    return "\n".join(textwrap.wrap(text, width))


def _curves(runs_root, algo, scenario, tag):
    base = Path(runs_root) / algo / scenario / tag
    curves = []
    for p in sorted(base.glob("seed*/eval_curve.csv")):
        d = pd.read_csv(p)
        if len(d):
            curves.append(d[["timesteps", "mean_reward"]].to_numpy())
    return curves


def fig_learning(results_dir, runs_root, out_dir, tag="final"):
    _style()
    scen = [s for s in ("stationary", "overdispersed", "seasonal_shock")
            if _curves(runs_root, "ppo", s, tag) or _curves(runs_root, "dqn", s, tag)]
    if not scen:
        print(f"learning: no eval_curve.csv under {runs_root}, skipped")
        return
    fig, axes = plt.subplots(1, len(scen), figsize=(4.4 * len(scen), 3.6))
    axes = np.atleast_1d(axes)
    for ax, sc in zip(axes, scen):
        refs = {}
        dev_csv = Path(results_dir) / "dev" / f"{sc}_all.csv"
        if dev_csv.exists():
            dv = pd.read_csv(dev_csv)
            dp_names = [x for x in dv.policy.unique() if str(x).startswith("dp")]
            for pol in ("time_aware_base_stock", "rf_v2") + tuple(dp_names[:1]):
                if (dv.policy == pol).any():
                    refs[pol] = dv[dv.policy == pol].reward.mean()
        # Policies that do not learn have no curve: they are drawn as horizontal reference lines,
        # each with its own line style, and named once in the figure legend (no in-plot labels,
        # which collided when two lines were close).
        # (label, colour, dash, width). Time-aware and Random Forest are almost equal on seasonal
        # demand, so time-aware is drawn wide underneath and Random Forest thin on top.
        styles = {"time_aware_base_stock": ("Time-aware base-stock", C_BASE["time_aware_base_stock"], "-", 4.0),
                  "rf_v2": ("Random Forest", C_BASE["rf_v2"], (0, (4, 3)), 1.6),
                  "dp": ("Exact DP (reference on seasonal)", C_BASE["dp"], (0, (1, 2)), 1.8)}
        for pol, val in refs.items():
            label, color, dash, lw = styles["dp" if pol.startswith("dp") else pol]
            ax.axhline(val, color=color, lw=lw, ls=dash, label=label,
                       alpha=0.55 if pol == "time_aware_base_stock" else 1.0,
                       zorder=1 if pol == "time_aware_base_stock" else 2)
        top = max(refs.values()) if refs else None
        for algo, color, name in (("ppo", C_PPO, "PPO"), ("dqn", C_DQN, "DQN")):
            cs = _curves(runs_root, algo, sc, tag)
            if not cs:
                continue
            lo_t = max(c[0, 0] for c in cs)
            hi_t = min(c[-1, 0] for c in cs)
            grid = np.linspace(lo_t, hi_t, 60)
            ys = np.stack([np.interp(grid, c[:, 0], c[:, 1]) for c in cs])
            ax.fill_between(grid / 1e6, ys.min(0), ys.max(0), color=color, alpha=0.18, lw=0)
            ax.plot(grid / 1e6, ys.mean(0), color=color, lw=2, label=f"{name} (mean of {len(cs)} seeds)")
            top = ys.max() if top is None else max(top, ys.max())
        if refs:
            floor = min(refs.values())
            bottom = floor - 900
            allc = _curves(runs_root, "ppo", sc, tag) + _curves(runs_root, "dqn", sc, tag)
            if allc and max(c[-1, 0] for c in allc) < 2e5:
                print(f"WARNING ({sc}): curves end before 0.2M steps - these look like a short test run.")
                bottom = min(bottom, min(float(c[:, 1].min()) for c in allc) - 100)
            ax.set_ylim(bottom, top + 120)
        ax.set_title(SCEN_TITLE[sc], fontsize=11, color=INK, loc="left")
        ax.set_xlabel("Training steps (millions)")
    # one legend for the whole figure, above the panels, so it never covers a curve
    h, l = axes[0].get_legend_handles_labels()
    for ax in axes[1:]:
        hh, ll = ax.get_legend_handles_labels()
        for a, b in zip(hh, ll):
            if b not in l:
                h.append(a); l.append(b)
    fig.legend(h, l, loc="upper right", ncol=3, fontsize=8.5, bbox_to_anchor=(1.0, 1.12))
    axes[0].set_ylabel("Mean reward, checkpoint-selection seeds")
    fig.text(0.01, -0.03, "Shaded band: min to max across training seeds. Early evaluations below the axis are cut off. Dashed and dotted lines are fixed policies: they do not learn, so they have no curve.",
             fontsize=8.5, color=INK2, ha="left", va="top")
    fig.tight_layout()
    _save(fig, out_dir, "fig_learning_curves")


# ---------------------------------------------------------------------------
# Figure 4: one episode, PPO next to the time-aware rule (needs a trained model)
# ---------------------------------------------------------------------------
def _trace(act_fn, env, seed, begin=None):
    obs, _ = env.reset(seed=int(seed))
    if begin is not None:
        begin(env.episode_demands)
    rows = []
    for t in range(env.horizon):
        a = int(act_fn(obs, env))
        obs, r, *_ , info = env.step(a)
        rows.append({"day": t, "demand": info["demand"], "order": info["executed_order"],
                     "stock": info["end_inventory"], "unmet": info["unmet"], "reward": float(r)})
    return pd.DataFrame(rows)


def fig_behavior(runs_root, tuning_dir, dp_dir, out_dir, scenario="seasonal_shock", algo="ppo",
                 train_seed=0, demand_seed=5007, tag="final"):
    _style()
    from environment.inventory_env import InventoryEnv
    from evaluation.policies import build_baselines
    from evaluation.sb3_eval import load_sb3

    run = Path(runs_root) / algo / scenario / tag / f"seed{train_seed}"
    if not (run / "best_model.zip").exists():
        print(f"behavior: no model at {run}, skipped")
        return
    if demand_seed >= 4000 and demand_seed < 4200:
        raise SystemExit("Pick a development seed (not 4000-4199) for the behaviour plot.")
    model, normalize = load_sb3(algo, run / "best_model.zip", run / "best_vecnormalize.pkl", scenario)
    pols = {p.name: p for p in build_baselines(["time_aware"], scenario,
                                               tuning_dir, None, dp_dir)}
    env = InventoryEnv(demand_scenario=scenario)
    traces = {}
    for name, pol in pols.items():
        traces[name] = _trace(pol.act, env, demand_seed, pol.begin_episode)

    def rl_act(obs, _env):
        a, _ = model.predict(normalize(obs[None, :]), deterministic=True)
        return a[0]
    traces[algo] = _trace(rl_act, env, demand_seed)

    style = {algo: (C_PPO if algo == "ppo" else C_DQN, algo.upper(), 2.0),
             "time_aware_base_stock": (C_BASE["time_aware_base_stock"], "Time-aware base-stock", 1.6)}
    fig, axes = plt.subplots(4, 1, figsize=(8.2, 8.0), sharex=True,
                             gridspec_kw={"height_ratios": [1, 1.2, 1.2, 1.2]})
    base = traces[algo]
    axes[0].bar(base.day, base.demand, color="#d6d5d0", width=0.9)
    axes[0].set_ylabel("Demand")
    axes[0].set_title(f"One {scenario.replace('_', ' ')} episode (demand seed {demand_seed})",
                      loc="left", fontsize=11, color=INK)
    for name in (algo, "time_aware_base_stock"):
        color, label, lw = style[name]
        tr = traces[name]
        total = tr.reward.sum()
        axes[1].plot(tr.day, tr.stock, color=color, lw=lw, label=f"{label} (total {total:,.0f})")
        axes[2].plot(tr.day, tr.order, color=color, lw=lw)
    axes[1].set_ylabel("Stock at end of day")
    axes[2].set_ylabel("Units ordered")
    # headroom above the stock curves so the legend sits clear of every line
    lo, hi = axes[1].get_ylim()
    axes[1].set_ylim(lo, hi + 0.45 * (hi - lo))
    axes[1].legend(loc="upper right", fontsize=8.5)
    cum = np.cumsum(traces[algo].reward.values) - np.cumsum(traces["time_aware_base_stock"].reward.values)
    axes[3].plot(base.day, cum, color=style[algo][0], lw=2)
    axes[3].axhline(0, color=INK2, lw=1)
    axes[3].set_ylabel(f"Cumulative reward,\n{algo.upper()} minus time-aware")
    axes[3].set_xlabel("Day")
    fig.tight_layout()
    _save(fig, out_dir, "fig_behavior")


# ---------------------------------------------------------------------------
# Extension figures (empirical scenario, M5 series): zero line = time-aware base-stock
# ---------------------------------------------------------------------------
EMP_WORLDS = [("nominal", "Fitted model (simulated)"),
              ("replay", "Historical replay (real windows)"),
              ("world_scale_1.1", "True demand +10%"),
              ("world_scale_1.2", "True demand +20%")]


def fig_emp_final(emp_dir, out_dir, stage="final", ref="time_aware_base_stock"):
    """Reward minus time-aware base-stock for DP, Random Forest, PPO, DQN in each evaluation world."""
    _style()
    emp_dir = Path(emp_dir) / stage
    worlds = [(k, t) for k, t in EMP_WORLDS if (emp_dir / f"{k}.csv").exists()]
    if not worlds:
        print(f"emp_final: no CSVs under {emp_dir}, skipped")
        return
    fig, axes = plt.subplots(1, len(worlds), figsize=(4.2 * len(worlds), 3.6), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, (key, title) in zip(axes, worlds):
        df = pd.read_csv(emp_dir / f"{key}.csv", keep_default_na=False)
        df["train_seed"] = pd.to_numeric(df["train_seed"], errors="coerce")
        rows = [("dp_fitted_model", "Exact DP (fitted model)", C_BASE["dp"]),
                ("rf_v2", "Random Forest", C_BASE["rf_v2"]),
                ("ppo", "PPO", C_PPO), ("dqn", "DQN", C_DQN)]
        rows = [r for r in rows if (df.policy == r[0]).any()]
        for i, (pol, label, color) in enumerate(rows):
            m, h = paired_diff(df, pol, ref)
            y = len(rows) - 1 - i
            ax.errorbar(m, y, xerr=h, fmt="o", color=color, ecolor=color, elinewidth=1.6, capsize=3,
                        markersize=7, markeredgecolor="white", markeredgewidth=1.2)
            ax.annotate(f"{m:+.0f}", (m, y), textcoords="offset points", xytext=(0, 9), ha="center",
                        fontsize=9, color=INK,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))
        ax.axvline(0, color=INK2, lw=1)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r[1] for r in rows][::-1])
        ax.set_title(title, fontsize=11, color=INK, loc="left")
        ax.set_xlabel("Reward minus time-aware")
        ax.grid(axis="y", visible=False)
        ax.set_ylim(-0.6, len(rows) - 0.35)
        lo, hi = ax.get_xlim()
        pad = 0.08 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
    n_note = "200 simulated paths" if stage == "final" else "100 simulated paths (development seeds)"
    fig.text(0.01, -0.04,
             f"M5 series FOODS_3_555 at store CA_1. Simulated worlds: {n_note}; replay: 43 overlapping real 90-day windows. "
             "Bars: 95% interval, over demand seeds (or windows) for non-RL policies and over 5 training seeds for PPO and DQN.\n"
             "Zero line = time-aware base-stock; higher is better. Demand is treated as equal to sales (a lower bound). "
             "The exact DP is optimal only under the fitted model.",
             fontsize=8.5, color=INK2, ha="left", va="top")
    fig.tight_layout()
    _save(fig, out_dir, "fig_emp_final_results")


def fig_emp_learning(emp_dir, runs_root, out_dir, tag="final", ref_stage="dev"):
    """Learning curves on the empirical scenario; fixed policies are horizontal lines (dev seeds)."""
    _style()
    ppo, dqn = _curves(runs_root, "ppo", "empirical", tag), _curves(runs_root, "dqn", "empirical", tag)
    if not (ppo or dqn):
        print(f"emp_learning: no eval_curve.csv under {runs_root}/*/empirical/{tag}, skipped")
        return
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    refs = {}
    csv = Path(emp_dir) / ref_stage / "nominal.csv"
    if csv.exists():
        dv = pd.read_csv(csv, keep_default_na=False)
        for pol in ("time_aware_base_stock", "rf_v2", "dp_fitted_model"):
            if (dv.policy == pol).any():
                refs[pol] = dv[dv.policy == pol].reward.mean()
    styles = {"time_aware_base_stock": ("Time-aware base-stock", C_BASE["time_aware_base_stock"], "-", 4.0),
              "rf_v2": ("Random Forest", C_BASE["rf_v2"], (0, (4, 3)), 1.6),
              "dp_fitted_model": ("Exact DP (fitted model)", C_BASE["dp"], (0, (1, 2)), 1.8)}
    for pol, val in refs.items():
        label, color, dash, lw = styles[pol]
        ax.axhline(val, color=color, lw=lw, ls=dash, label=label,
                   alpha=0.55 if pol == "time_aware_base_stock" else 1.0,
                   zorder=1 if pol == "time_aware_base_stock" else 2)
    top = max(refs.values()) if refs else None
    for cs, color, name in ((ppo, C_PPO, "PPO"), (dqn, C_DQN, "DQN")):
        if not cs:
            continue
        lo_t = max(c[0, 0] for c in cs)
        hi_t = min(c[-1, 0] for c in cs)
        grid = np.linspace(lo_t, hi_t, 60)
        ys = np.stack([np.interp(grid, c[:, 0], c[:, 1]) for c in cs])
        ax.fill_between(grid / 1e6, ys.min(0), ys.max(0), color=color, alpha=0.18, lw=0)
        ax.plot(grid / 1e6, ys.mean(0), color=color, lw=2, label=f"{name} (mean of {len(cs)} seeds)")
        top = ys.max() if top is None else max(top, ys.max())
    if refs:
        bottom = min(refs.values()) - 900
        short = [c[-1, 0] for c in (ppo + dqn)]
        if short and max(short) < 2e5:
            # a short pipeline test, not a real run: show the whole curve instead of cutting it off
            print("WARNING: curves end before 0.2M steps - these look like a short test run, not the final runs.")
            low = min(float(c[:, 1].min()) for c in (ppo + dqn))
            bottom = min(bottom, low - 100)
        ax.set_ylim(bottom, top + 120)
    ax.set_title(SCEN_TITLE["empirical"], fontsize=11, color=INK, loc="left")
    ax.set_xlabel("Training steps (millions)")
    ax.set_ylabel("Mean reward, checkpoint-selection seeds")
    ax.legend(loc="lower right", fontsize=8.5)
    fig.text(0.01, -0.03, "Shaded band: min to max across training seeds. Early evaluations below the axis are cut off. "
             "Horizontal lines are fixed policies: they do not learn.", fontsize=8.5, color=INK2, ha="left", va="top")
    fig.tight_layout()
    _save(fig, out_dir, "fig_emp_learning_curves")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--which", nargs="*", default=["final", "ablation", "learning", "behavior"],
                    choices=["final", "ablation", "learning", "behavior", "emp_final", "emp_learning"])
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--runs-dir", default="runs")
    ap.add_argument("--out-dir", default="figures")
    ap.add_argument("--tuning-dir", default="results/baseline_tuning")
    ap.add_argument("--dp-dir", default="models/dp")
    ap.add_argument("--behavior-seed", type=int, default=5007,
                    help="a development demand seed (never 4000-4199)")
    ap.add_argument("--behavior-algo", choices=["ppo", "dqn"], default="ppo")
    ap.add_argument("--emp-dir", default="results/emp/FOODS_3_555__CA_1",
                    help="extension results folder (contains dev/ and final/)")
    ap.add_argument("--emp-stage", choices=["dev", "final"], default="final")
    args = ap.parse_args()

    if "emp_final" in args.which:
        fig_emp_final(args.emp_dir, args.out_dir, stage=args.emp_stage)
    if "emp_learning" in args.which:
        fig_emp_learning(args.emp_dir, args.runs_dir, args.out_dir)
    if "final" in args.which:
        fig_final(args.results_dir, args.out_dir)                       # zero line = time-aware
    if "ablation" in args.which:
        fig_ablation(args.results_dir, args.out_dir)
    if "learning" in args.which:
        fig_learning(args.results_dir, args.runs_dir, args.out_dir)
    if "behavior" in args.which:
        fig_behavior(args.runs_dir, args.tuning_dir, args.dp_dir, args.out_dir,
                     algo=args.behavior_algo, demand_seed=args.behavior_seed)


if __name__ == "__main__":
    main()
