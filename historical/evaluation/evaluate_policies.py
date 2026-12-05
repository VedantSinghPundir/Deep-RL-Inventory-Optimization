"""
One evaluation script for every policy (replaces evaluate_ppo.py / evaluate_dqn.py).

Examples
  # development look at the baselines on the checkpoint-selection seeds
  python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds checkpoint_selection \
      --baselines time_aware rf dp \
      --out results/dev/seasonal_shock_baselines.csv

  # baselines + all trained RL runs (best checkpoints, every training seed found)
  python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds checkpoint_selection \
      --rl-algos ppo dqn --out results/dev/seasonal_shock_all.csv

  # sensitivity to an unseen shock size / timing (paired with the nominal demand noise)
  python -m evaluation.evaluate_policies ... --shock-size 24
  python -m evaluation.evaluate_policies ... --shock-start 78

  # FINAL test (once, after tagging v1-frozen)
  python -m evaluation.evaluate_policies --scenario seasonal_shock --seeds final_test --final \
      --rl-algos ppo dqn --out results/final/seasonal_shock.csv

One CSV row per (policy, training seed, demand seed) with every reward component, so any
metric can be recomputed later without re-simulating. A <out>.meta.json file records the
tuned parameters, package versions, git commit and config hash.
"""

import argparse
import csv
import json
from pathlib import Path

from common.run_meta import collect_meta
from common.seeds import forbid_final, overlaps, parse_seeds
from configs import experiment as cfg
from environment.demand_variants import seasonal_shock_demand
from environment.inventory_env import InventoryEnv
from evaluation.metrics import EPISODE_FIELDS, EpisodeAccumulator
from evaluation.policies import build_baselines
from evaluation.sb3_eval import load_sb3, rollout_batch

COLUMNS = ["scenario", "variant", "policy", "train_seed", "checkpoint", "demand_seed",
           *EPISODE_FIELDS]


def run_episode(policy, scenario, seed, demands=None):
    env = InventoryEnv(demand_scenario=scenario)
    options = None if demands is None else {"fixed_demands": demands}
    obs, _ = env.reset(seed=int(seed), options=options)
    policy.begin_episode(env.episode_demands)
    acc = EpisodeAccumulator()
    for _ in range(cfg.HORIZON):
        obs, _, terminated, truncated, info = env.step(int(policy.act(obs, env)))
        acc.add(info)
        if terminated or truncated:
            break
    env.close()
    return acc.result()


def find_rl_runs(root, algo, scenario, tag):
    base = Path(root) / algo / scenario / tag
    return sorted(base.glob("seed*")) if base.exists() else []


def baseline_cli_name(value):
    """Expose ``rf`` publicly while accepting the frozen ``rf_v2`` alias."""
    return "rf" if value == "rf_v2" else value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", choices=cfg.ALL_SCENARIOS, required=True)
    ap.add_argument("--seeds", required=True,
                    help="named range (e.g. checkpoint_selection, final_test) or 'lo-hi'")
    ap.add_argument("--baselines", nargs="*", default=[], type=baseline_cli_name,
                    choices=["time_aware", "rf", "dp"],
                    help="retained classical methods")
    ap.add_argument("--rl-algos", nargs="*", default=[], choices=["ppo", "dqn"])
    ap.add_argument("--rl-root", default="runs")
    ap.add_argument("--rl-tag", default="final")
    ap.add_argument("--rl-checkpoint", choices=["best", "final"], default="best")
    ap.add_argument("--tuning-dir", default="results/baseline_tuning")
    ap.add_argument("--dp-dir", default="models/dp")
    # --- extension (empirical scenario) options -------------------------------
    ap.add_argument("--empirical-params", default=None,
                    help="fitted-series JSON (sets EMPIRICAL_PARAMS); default data/empirical/active.json")
    ap.add_argument("--world-scale", type=float, default=None,
                    help="multiply true simulated demand means (sensitivity; baselines keep their fitted belief)")
    ap.add_argument("--param-uncertainty", action="store_true",
                    help="draw demand parameters from the fit's sampling distribution for every path")
    ap.add_argument("--replay", action="store_true",
                    help="evaluate on HISTORICAL held-out 90-day windows of the fitted series (not simulated)")
    ap.add_argument("--shock-size", type=float, default=None)
    ap.add_argument("--shock-start", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--final", action="store_true",
                    help="a single protected final evaluation (requires a clean tagged checkout)")
    ap.add_argument("--allow-overwrite", action="store_true")
    args = ap.parse_args()

    import os
    if args.empirical_params:
        os.environ["EMPIRICAL_PARAMS"] = str(args.empirical_params)
    if args.world_scale is not None:
        os.environ["EMPIRICAL_WORLD_SCALE"] = str(args.world_scale)
    if args.param_uncertainty:
        os.environ["EMPIRICAL_PARAM_UNCERTAINTY"] = "1"
    if (args.replay or args.world_scale is not None or args.param_uncertainty) and args.scenario != "empirical":
        raise SystemExit("--replay/--world-scale/--param-uncertainty apply to --scenario empirical only.")

    seeds = list(parse_seeds(args.seeds))
    out = Path(args.out)
    meta = collect_meta({"args": vars(args)})

    # --- guards for the reserved final-test seeds ----------------------------
    synthetic_final = overlaps(seeds, "final_test")
    empirical_final = args.scenario == "empirical" and overlaps(seeds, "emp_final_test")
    if synthetic_final or empirical_final:
        if not args.final:
            forbid_final(seeds, "development evaluation (pass --final only for the frozen run)")
        if out.exists() and (empirical_final or not args.allow_overwrite):
            raise SystemExit(f"{out} exists: the final test is run once. "
                             "Do not overwrite the frozen output.")
        required_tag = "v1-frozen" if synthetic_final else None
        wrong_tag = meta["git_tag"] != required_tag if required_tag else not meta["git_tag"]
        if wrong_tag or meta["git_dirty"]:
            expected = "tag v1-frozen" if synthetic_final else "an approved empirical snapshot tag"
            raise SystemExit("--final requires a clean, approved tagged checkout. "
                             f"Expected {expected}; do not reuse reserved seeds from a dirty or untagged checkout.")
    elif args.final:
        raise SystemExit("--final is only for the configured final-test seeds for this scenario.")

    # --- demand paths ---------------------------------------------------------
    demands = None
    variant = "nominal"
    if args.scenario == "empirical":
        parts = []
        if args.world_scale is not None:
            parts.append(f"world_scale={args.world_scale:g}")
        if args.param_uncertainty:
            parts.append("param_uncertainty")
        if parts:
            variant = ",".join(parts)
    if args.replay:
        from environment import empirical_demand
        pj = json.loads(empirical_demand.params_path().read_text())
        import numpy as np
        demands = [np.asarray(w, dtype=np.int64) for w in pj["replay_windows_test"]["windows"]]
        seeds = list(range(len(demands)))      # "demand_seed" column = index of the historical window
        variant = "historical_replay_test_windows"
    if args.shock_size is not None or args.shock_start is not None:
        if args.scenario != "seasonal_shock":
            raise SystemExit("--shock-size/--shock-start apply to seasonal_shock only.")
        size = 12.0 if args.shock_size is None else args.shock_size
        demands = [seasonal_shock_demand(s, shock_size=size, shock_start=args.shock_start)
                   for s in seeds]
        variant = f"shock_size={size:g}" + (f",start={args.shock_start}" if args.shock_start is not None else "")

    rows = []

    def emit(policy, train_seed, checkpoint, results):
        for s, r in zip(seeds, results):
            rows.append({"scenario": args.scenario, "variant": variant, "policy": policy,
                         "train_seed": train_seed, "checkpoint": checkpoint,
                         "demand_seed": s, **r})

    used_params = {}
    for pol in build_baselines(args.baselines, args.scenario, args.tuning_dir, args.dp_dir):
        print(f"[baseline] {pol.name} {pol.params}", flush=True)
        results = [run_episode(pol, args.scenario, s, None if demands is None else demands[i])
                   for i, s in enumerate(seeds)]
        emit(pol.name, "", "", results)
        used_params[pol.name] = pol.params

    for algo in args.rl_algos:
        runs = find_rl_runs(args.rl_root, algo, args.scenario, args.rl_tag)
        if not runs:
            print(f"[rl] no runs found for {algo}/{args.scenario}/{args.rl_tag} under {args.rl_root}")
        for run in runs:
            summary = json.loads((run / "train_summary.json").read_text())
            model, normalize = load_sb3(
                algo, run / f"{args.rl_checkpoint}_model.zip",
                run / f"{args.rl_checkpoint}_vecnormalize.pkl", args.scenario)
            results = rollout_batch(model, normalize, args.scenario, seeds,
                                    summary.get("ablation", "none"), demands)
            emit(algo, summary["train_seed"], args.rl_checkpoint, results)
            print(f"[rl] {algo} seed{summary['train_seed']} {args.rl_checkpoint}: "
                  f"{sum(r['reward'] for r in results) / len(results):.1f}", flush=True)
            used_params[f"{algo}/seed{summary['train_seed']}"] = {
                "run_dir": str(run), "hparams": summary["hparams"],
                "timesteps": summary["timesteps"], "ablation": summary.get("ablation", "none")}

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    meta["policy_params"] = used_params
    meta["seeds"] = [seeds[0], seeds[-1]]
    meta["variant"] = variant
    Path(str(out) + ".meta.json").write_text(json.dumps(meta, indent=2, default=str))
    print(f"\nWrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
