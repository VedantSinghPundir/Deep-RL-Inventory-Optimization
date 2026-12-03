"""
Tune the classical baselines per scenario on the baseline-tuning seeds (7000-7099).

    python -m evaluation.tune_baselines                       # all scenarios
    python -m evaluation.tune_baselines --scenarios seasonal_shock

Tunes, for each scenario:
  static_base_stock      B
  time_aware_base_stock  S, taper_start, taper_slope
  rf_v2                  safety stock S (needs models/rf_v2/rf_v2_<scenario>.joblib;
                         run  python -m training.train_rf_v2  first)
RF-V1 is kept exactly as originally defined (safety stock 12, coverage 3 days).

Result: results/baseline_tuning/<scenario>.json. Ties go to the smaller value.
Uses the vectorised simulator (evaluation/fast_sim.py) only for speed.
"""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np

from common.run_meta import write_meta
from common.seeds import forbid_final
from configs import experiment as cfg
from environment.demand_generator import generate_demand
from evaluation import fast_sim


def tune_scenario(scenario, rf_dir, seeds):
    demands = np.stack([generate_demand(scenario, cfg.HORIZON, s) for s in seeds])
    out = {"scenario": scenario, "tuning_seeds": [seeds.start, seeds.stop - 1]}

    # static base-stock ------------------------------------------------------
    scores = {B: fast_sim.simulate(demands, fast_sim.static_order_fn(B))[0]
              for B in cfg.STATIC_B_GRID}
    best_B = max(sorted(scores), key=lambda b: scores[b])
    out["static_base_stock"] = {"B": best_B, "tuning_reward": scores[best_B]}
    out["static_top5"] = sorted(scores.items(), key=lambda kv: -kv[1])[:5]

    # time-aware base-stock --------------------------------------------------
    best, grid = None, []
    for S in cfg.TIME_AWARE_S_GRID:
        for start in cfg.TIME_AWARE_TAPER_START_GRID:
            slopes = [0.0] if start >= cfg.HORIZON else cfg.TIME_AWARE_TAPER_SLOPE_GRID
            for slope in slopes:
                params = {"S": S, "taper_start": start, "taper_slope": slope}
                v = fast_sim.simulate(demands, fast_sim.time_aware_order_fn(scenario, params))[0]
                grid.append((v, params))
                if best is None or v > best[0]:
                    best = (v, params)
    out["time_aware_base_stock"] = {**best[1], "tuning_reward": best[0]}
    out["time_aware_top5"] = [(v, p) for v, p in sorted(grid, key=lambda x: -x[0])[:5]]

    # RF-V2 safety stock -----------------------------------------------------
    rf_path = Path(rf_dir) / f"rf_v2_{scenario}.joblib"
    if rf_path.exists():
        rf = joblib.load(rf_path)
        forecasts = fast_sim.rf_v2_forecasts(rf, demands, cfg.cycle_period(scenario))
        rs = {S: fast_sim.simulate(demands, fast_sim.rf_v2_order_fn(forecasts, S))[0]
              for S in cfg.RF_SAFETY_GRID}
        best_S = max(sorted(rs), key=lambda s: rs[s])
        out["rf_v2"] = {"safety_stock": best_S, "tuning_reward": rs[best_S],
                        "model": str(rf_path)}
    else:
        out["rf_v2"] = None
        print(f"  (no RF-V2 model at {rf_path}; skipped -- train it first)")

    out["rf_v1"] = {"safety_stock": 12, "coverage_days": 3,
                    "note": "original baseline, unchanged and not retuned"}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", nargs="+", default=list(cfg.SCENARIOS))
    ap.add_argument("--rf-dir", default="models/rf_v2")
    ap.add_argument("--out-dir", default="results/baseline_tuning")
    args = ap.parse_args()

    seeds = cfg.seed_range("baseline_tuning")
    forbid_final(seeds, "baseline tuning")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for scenario in args.scenarios:
        print(f"\n[{scenario}] tuning on seeds {seeds.start}-{seeds.stop - 1}")
        res = tune_scenario(scenario, args.rf_dir, seeds)
        print(f"  static base-stock   B={res['static_base_stock']['B']}  "
              f"reward={res['static_base_stock']['tuning_reward']:.2f}")
        ta = res["time_aware_base_stock"]
        print(f"  time-aware          S={ta['S']} taper_start={ta['taper_start']} "
              f"slope={ta['taper_slope']}  reward={ta['tuning_reward']:.2f}")
        if res["rf_v2"]:
            print(f"  RF-V2               S={res['rf_v2']['safety_stock']}  "
                  f"reward={res['rf_v2']['tuning_reward']:.2f}")
        (out_dir / f"{scenario}.json").write_text(json.dumps(res, indent=2))
        write_meta(out_dir / f"{scenario}.meta.json")


if __name__ == "__main__":
    main()
