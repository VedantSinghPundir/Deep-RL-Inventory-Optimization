"""
Equal-budget random hyperparameter search for DQN and PPO.

    python -m training.tune_rl --algo ppo --scenario seasonal_shock
    python -m training.tune_rl --algo dqn --scenario seasonal_shock

Both algorithms get the same number of configurations (cfg.N_TUNING_CONFIGS) and the
same timestep budget (cfg.TUNING_TIMESTEPS). Config 0 is always the algorithm's
default; the others are sampled with a fixed RNG seed so the search is reproducible.
Each configuration is trained with TWO tuning seeds (100 and 101, disjoint from the final
training seeds 0-4) and scored by the mean of their best rewards on the checkpoint-selection
seeds (5000-5099), because one PPO/DQN run is too noisy to rank configurations.
Final-test seeds are never used.

Output: results/tuning/<algo>_<scenario>.csv and <algo>_<scenario>_best.json.
Final runs then use the best config with fresh training seeds (training.train_rl).
"""

import argparse
import csv
import json
import random
from pathlib import Path

from common.run_meta import write_meta
from configs import experiment as cfg
from training.train_rl import DEFAULTS, train

SPACES = {"ppo": cfg.PPO_SPACE, "dqn": cfg.DQN_SPACE}


def sample_configs(algo, n, sampler_seed=cfg.TUNING_SAMPLER_SEED):
    rng = random.Random(f"{sampler_seed}-{algo}")
    space = SPACES[algo]
    configs = [dict(DEFAULTS[algo])]                    # config 0 = defaults
    seen = {json.dumps(configs[0], sort_keys=True)}
    attempts = 0
    while len(configs) < n and attempts < 10_000:
        attempts += 1
        c = dict(DEFAULTS[algo])
        for k, values in space.items():
            c[k] = rng.choice(values)
        if algo == "ppo" and (c["n_steps"] * cfg.N_ENVS) % c["batch_size"] != 0:
            continue
        key = json.dumps(c, sort_keys=True)
        if key not in seen:
            seen.add(key)
            configs.append(c)
    return configs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", choices=["ppo", "dqn"], required=True)
    ap.add_argument("--scenario", choices=cfg.ALL_SCENARIOS, required=True)
    ap.add_argument("--n-configs", type=int, default=cfg.N_TUNING_CONFIGS)
    ap.add_argument("--timesteps", type=int, default=cfg.TUNING_TIMESTEPS)
    ap.add_argument("--tune-seeds", type=int, nargs="+", default=[100, 101])
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--out-dir", default="runs")
    ap.add_argument("--results-dir", default="results/tuning")
    ap.add_argument("--start-at", type=int, default=0, help="resume: skip configs below this index")
    args = ap.parse_args()

    configs = sample_configs(args.algo, args.n_configs)
    res_dir = Path(args.results_dir)
    res_dir.mkdir(parents=True, exist_ok=True)
    csv_path = res_dir / f"{args.algo}_{args.scenario}.csv"
    rows = []
    if args.start_at > 0 and csv_path.exists():
        rows = list(csv.DictReader(open(csv_path)))
        rows = [r for r in rows if int(r["config_index"]) < args.start_at]

    for i, hp in enumerate(configs):
        if i < args.start_at:
            continue
        print(f"\n=== {args.algo} {args.scenario} config {i + 1}/{len(configs)}: {hp}", flush=True)
        runs = [train(args.algo, args.scenario, ts, args.timesteps, hp, args.out_dir,
                      tag=f"tune_cfg{i:02d}", device=args.device, verbose=0)
                for ts in args.tune_seeds]
        per_seed = [r["best_selection_reward"] for r in runs]
        rows.append({
            "config_index": i,
            "best_selection_reward": sum(per_seed) / len(per_seed),
            "per_seed_rewards": json.dumps(per_seed),
            "final_selection_reward": sum(r["final_selection_reward"] for r in runs) / len(runs),
            "hparams": json.dumps(hp),
        })
        with open(csv_path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    best = max(rows, key=lambda r: float(r["best_selection_reward"]))
    out = {
        "algo": args.algo, "scenario": args.scenario,
        "config_index": int(best["config_index"]),
        "selection_reward": float(best["best_selection_reward"]),
        "hparams": json.loads(best["hparams"]),
        "n_configs": len(rows), "tuning_timesteps": args.timesteps,
    }
    (res_dir / f"{args.algo}_{args.scenario}_best.json").write_text(json.dumps(out, indent=2))
    write_meta(res_dir / f"{args.algo}_{args.scenario}.meta.json")
    print(f"\nBest config #{out['config_index']}: reward {out['selection_reward']:.1f}\n{out['hparams']}")


if __name__ == "__main__":
    main()
