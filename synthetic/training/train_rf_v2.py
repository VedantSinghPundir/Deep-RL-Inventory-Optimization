"""
Train Random Forest forecasters (legacy artifact identifier: rf_v2).

    python -m training.train_rf_v2                      # all scenarios
    python -m training.train_rf_v2 --scenarios seasonal_shock

Training seeds: SEED_RANGES["rf_train"]; forecast check on SEED_RANGES["rf_val"].
The safety stock is NOT chosen here (see evaluation/tune_baselines.py).
"""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from baselines.rf_v2 import FEATURE_NAMES, build_dataset
from baselines.time_aware_base_stock import expected_rate
from common.run_meta import write_meta
from common.seeds import forbid_final
from configs import experiment as cfg


def oracle_profile_forecast(scenario, X):
    """3-day expected demand from the known nominal profile, for comparison."""
    day_frac = X[:, FEATURE_NAMES.index("day_frac")]
    days = np.rint(day_frac * cfg.HORIZON).astype(int)
    return np.array([
        sum(expected_rate(scenario, d + k) for k in range(cfg.LEAD_TIME + 1) if d + k < cfg.HORIZON)
        for d in days
    ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", nargs="+", default=list(cfg.SCENARIOS))
    ap.add_argument("--model-dir", default="models/rf_v2")
    ap.add_argument("--n-train-episodes", type=int, default=cfg.RF_N_TRAIN_EPISODES)
    args = ap.parse_args()

    lo, _ = cfg.SEED_RANGES["rf_train"]
    train_seeds = range(lo, lo + args.n_train_episodes)
    val_seeds = cfg.seed_range("rf_val")
    forbid_final(train_seeds, "Random Forest training")
    forbid_final(val_seeds, "Random Forest validation")

    out_dir = Path(args.model_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for scenario in args.scenarios:
        X, y = build_dataset(scenario, train_seeds)
        Xv, yv = build_dataset(scenario, val_seeds)
        print(f"\n[{scenario}] train rows={len(X)} val rows={len(Xv)}")

        rf = RandomForestRegressor(n_jobs=-1, **cfg.RF_PARAMS)
        rf.fit(X, y)
        pred = rf.predict(Xv)

        def metrics(p):
            return {
                "mae": float(mean_absolute_error(yv, p)),
                "rmse": float(np.sqrt(mean_squared_error(yv, p))),
            }

        report = {
            "scenario": scenario,
            "rf_v2": metrics(pred),
            "constant_60": metrics(np.full_like(yv, 3 * cfg.POISSON_MEAN)),
            "oracle_profile": metrics(oracle_profile_forecast(scenario, Xv)),
            "train_seeds": [train_seeds.start, train_seeds.stop - 1],
            "val_seeds": [val_seeds.start, val_seeds.stop - 1],
        }
        for name in ("rf_v2", "constant_60", "oracle_profile"):
            m = report[name]
            print(f"  {name:<15} MAE={m['mae']:.3f}  RMSE={m['rmse']:.3f}")

        joblib.dump(rf, out_dir / f"rf_v2_{scenario}.joblib")
        (out_dir / f"rf_v2_{scenario}.metrics.json").write_text(json.dumps(report, indent=2))
        write_meta(out_dir / f"rf_v2_{scenario}.meta.json", {"rf_params": cfg.RF_PARAMS})
        print(f"  saved {out_dir / f'rf_v2_{scenario}.joblib'}")


if __name__ == "__main__":
    main()
