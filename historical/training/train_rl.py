"""
Train one DQN or PPO agent on one demand scenario (scenario-adapted RL, Experiment B).

    python -m training.train_rl --algo ppo --scenario seasonal_shock --seed 0 \
        --timesteps 1500000 --hparams-json results/tuning/ppo_seasonal_shock_best.json

What this script does that the earlier training scripts did not:
  * VecNormalize on observations (stats saved with every model; evaluation loads them);
  * several parallel environments;
  * discount gamma = 0.99, reward scaling 0.01 for training only;
  * checkpoint selection on seeds 5000-5099 after updates, with a fixed rule;
  * writes the config, package versions and git hash next to the model;
  * refuses training seeds that could collide with a reserved evaluation range.

Outputs (under --out-dir/<algo>/<scenario>/<tag>/seed<k>/):
  best_model.zip  best_vecnormalize.pkl  final_model.zip  final_vecnormalize.pkl
  eval_curve.csv  train_summary.json  train_summary.meta.json
"""

import argparse
import hashlib
import json
import time
from pathlib import Path

from stable_baselines3 import DQN, PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

from common.run_meta import write_meta
from common.seeds import check_rl_train_seed, forbid_final
from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from environment.obs_masks import MASKS, MaskObservation
from environment.rl_wrappers import RewardScaleWrapper
from training.rl_callbacks import SelectionEvalCallback

DEFAULTS = {"ppo": cfg.PPO_DEFAULTS, "dqn": cfg.DQN_DEFAULTS}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_env_fn(scenario, ablation):
    def _fn():
        env = InventoryEnv(demand_scenario=scenario)
        if ablation != "none":
            env = MaskObservation(env, ablation)
        env = RewardScaleWrapper(env, scale=cfg.RL_REWARD_SCALE)
        return Monitor(env)
    return _fn


def build_model(algo, venv, hp, seed, device, verbose):
    hp = dict(hp)
    gamma = hp.pop("gamma", cfg.RL_GAMMA)
    net_arch = hp.pop("net_arch")
    common = dict(policy="MlpPolicy", env=venv, gamma=gamma, seed=seed, device=device,
                  verbose=verbose, policy_kwargs={"net_arch": net_arch})
    if algo == "ppo":
        return PPO(**common, **hp)
    return DQN(**common, **hp)


def train(algo, scenario, seed, timesteps, hparams=None, out_dir="runs", tag="final",
          device="cpu", n_envs=cfg.N_ENVS, vecnorm=True, ablation="none",
          eval_freq=cfg.EVAL_FREQ_TIMESTEPS, verbose=0):
    check_rl_train_seed(seed)
    eval_seeds = cfg.seed_range("checkpoint_selection")
    forbid_final(eval_seeds, "checkpoint selection")

    hp = dict(DEFAULTS[algo])
    if hparams:
        hp.update(hparams)

    run_dir = Path(out_dir) / algo / scenario / tag / f"seed{seed}"
    run_dir.mkdir(parents=True, exist_ok=True)

    venv = DummyVecEnv([make_env_fn(scenario, ablation) for _ in range(n_envs)])
    if vecnorm:
        venv = VecNormalize(venv, norm_obs=True, norm_reward=False, clip_obs=10.0,
                            gamma=hp.get("gamma", cfg.RL_GAMMA))

    model = build_model(algo, venv, hp, seed, device, verbose)
    callback = SelectionEvalCallback(scenario, eval_seeds, eval_freq, run_dir,
                                     ablation=ablation, verbose=verbose)

    t0 = time.time()
    model.learn(total_timesteps=timesteps, callback=callback)
    train_seconds = time.time() - t0

    # The end-of-training model is a selection candidate too.
    final_stats = callback.evaluate_and_maybe_save(model.num_timesteps)
    model.save(run_dir / "final_model")
    if vecnorm:
        venv.save(str(run_dir / "final_vecnormalize.pkl"))
    callback.write_history(run_dir / "eval_curve.csv")

    summary = {
        "algo": algo, "scenario": scenario, "train_seed": seed, "tag": tag,
        "timesteps": int(model.num_timesteps), "n_envs": n_envs, "device": device,
        "vecnormalize": vecnorm, "ablation": ablation, "hparams": hp,
        "gamma": hp.get("gamma", cfg.RL_GAMMA),
        "selection_seeds": [eval_seeds.start, eval_seeds.stop - 1],
        "best_timesteps": callback.best_timesteps,
        "best_selection_reward": callback.best_reward,
        "final_selection_reward": final_stats["mean_reward"],
        "best_model_sha256": sha256_file(run_dir / "best_model.zip"),
        "final_model_sha256": sha256_file(run_dir / "final_model.zip"),
        "train_seconds": train_seconds,
        "steps_per_second": model.num_timesteps / max(train_seconds, 1e-9),
    }
    (run_dir / "train_summary.json").write_text(json.dumps(summary, indent=2))
    write_meta(run_dir / "train_summary.meta.json", {"hparams": hp})
    venv.close()
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", choices=["ppo", "dqn"], required=True)
    ap.add_argument("--scenario", choices=cfg.ALL_SCENARIOS, required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--timesteps", type=int, default=None)
    ap.add_argument("--hparams-json", default=None,
                    help="JSON file with hyperparameters (e.g. tuning output).")
    ap.add_argument("--use-defaults", action="store_true",
                    help="Allow running without a tuned config.")
    ap.add_argument("--out-dir", default="runs")
    ap.add_argument("--tag", default="final")
    ap.add_argument("--device", default="cpu",
                    help="cpu is usually fastest for these small MLPs; use cuda to test.")
    ap.add_argument("--n-envs", type=int, default=cfg.N_ENVS)
    ap.add_argument("--no-vecnorm", action="store_true")
    ap.add_argument("--ablation", choices=list(MASKS), default="none")
    ap.add_argument("--eval-freq", type=int, default=cfg.EVAL_FREQ_TIMESTEPS)
    ap.add_argument("--verbose", type=int, default=1)
    args = ap.parse_args()

    hparams = None
    if args.hparams_json:
        blob = json.loads(Path(args.hparams_json).read_text())
        hparams = blob.get("hparams", blob)
    elif not args.use_defaults:
        default_path = Path("results/tuning") / f"{args.algo}_{args.scenario}_best.json"
        if default_path.exists():
            hparams = json.loads(default_path.read_text())["hparams"]
            print(f"Using tuned hyperparameters from {default_path}")
        else:
            raise SystemExit(
                f"No tuned config at {default_path}. Run training.tune_rl first, pass "
                "--hparams-json, or add --use-defaults to proceed untuned (and say so)."
            )

    timesteps = args.timesteps or cfg.FINAL_TIMESTEPS[args.algo]
    summary = train(args.algo, args.scenario, args.seed, timesteps, hparams, args.out_dir,
                    args.tag, args.device, args.n_envs, not args.no_vecnorm, args.ablation,
                    args.eval_freq, args.verbose)
    print(json.dumps({k: summary[k] for k in (
        "algo", "scenario", "train_seed", "timesteps", "best_timesteps",
        "best_selection_reward", "final_selection_reward", "steps_per_second")}, indent=2))


if __name__ == "__main__":
    main()
