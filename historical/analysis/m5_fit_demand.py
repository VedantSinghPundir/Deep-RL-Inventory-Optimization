"""
Fit the empirical demand model for one M5 item-store series (chronological split, no test leakage).

Usage:  python analysis/m5_fit_demand.py [primary|backup1|backup2|backup3|<item_id>:<store_id>]

Model family chosen on the VALIDATION block by held-out log score:
  A: constant mean, NB2         B: weekday-specific means, NB2 (7 means + size)
Final parameters are refit on train+validation. Test block is untouched here (diagnostics only).
Episode day 0 is defined as a MONDAY; weekday_mean[j] is the mean for episode day j (mod 7).
Sales are treated as demand (M5 has no stock data) -> estimates are lower bounds. Days with
zero sales are NOT flagged censored in the base fit; a sensitivity fit that drops them is reported.
Output: data/empirical/params/<item>__<store>.json
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from censored_mle import fit_count_model, heldout_loglik, randomized_pit

M5 = Path("data/raw/m5"); SEL = Path("data/empirical/selection.json")
TRAIN_FRAC, VAL_FRAC = 0.6, 0.2


def load_series(item, store):
    s = pd.read_csv(M5 / "sales_train_evaluation.csv")
    cal = pd.read_csv(M5 / "calendar.csv", parse_dates=["date"])
    row = s[(s.item_id == item) & (s.store_id == store)].iloc[0]
    d = row[[c for c in s.columns if c.startswith("d_")]].to_numpy(float)
    first = int((d > 0).argmax())
    dates = cal.date.iloc[first:len(d)].reset_index(drop=True)
    return d[first:], dates


def onehot(wd):
    X = np.zeros((len(wd), 7)); X[np.arange(len(wd)), wd] = 1; return X


def main(which="primary"):
    sel = json.loads(SEL.read_text())
    if which == "primary": c = sel["primary"]
    elif which.startswith("backup"): c = sel["backups"][int(which[6:]) - 1]
    else: c = dict(zip(("item_id", "store_id"), which.split(":")))
    item, store = c["item_id"], c["store_id"]
    y, dates = load_series(item, store)
    n = len(y); ntr, nva = int(n * TRAIN_FRAC), int(n * VAL_FRAC)
    sl = dict(train=slice(0, ntr), val=slice(ntr, ntr + nva), test=slice(ntr + nva, n))
    wd = dates.dt.weekday.to_numpy()          # Monday = 0
    X7 = onehot(wd); X1 = np.ones((n, 1))
    out = {"item_id": item, "store_id": store, "n_days": n, "dates": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
           "splits": {k: [str(dates.iloc[v.start].date()), str(dates.iloc[v.stop - 1].date()), v.stop - v.start] for k, v in sl.items()},
           "block_means": {k: float(y[v].mean()) for k, v in sl.items()},
           "block_vmr": {k: float(y[v].var() / y[v].mean()) for k, v in sl.items()},
           "zero_share": {k: float((y[v] == 0).mean()) for k, v in sl.items()},
           "note": "sales treated as demand; lower bound (no inventory data in M5)"}
    # --- model choice on validation ---------------------------------------
    cand = {}
    for name, X in (("A_const", X1), ("B_weekday", X7)):
        f = fit_count_model(y[sl["train"]], X[sl["train"]], family="nb", with_se=False)
        cand[name] = {"val_loglik": heldout_loglik(f, y[sl["val"]], X[sl["val"]]), "val_n": nva,
                      "train_loglik": f.loglik}
    out["model_choice"] = cand
    best = max(cand, key=lambda k: cand[k]["val_loglik"])
    out["chosen"] = best
    # --- final refit on train+val -----------------------------------------
    tv = slice(0, ntr + nva)
    Xs = X7 if best == "B_weekday" else X1
    f = fit_count_model(y[tv], Xs[tv], family="nb")
    mu7 = np.exp(f.beta) if best == "B_weekday" else np.full(7, float(np.exp(f.beta[0])))
    theta = np.append(f.beta, np.log(f.r))
    if best == "A_const":   # expand to the 7-parameter layout so the downstream code is uniform
        J = np.zeros((8, len(theta))); J[:7, 0] = 1; J[7, 1] = 1
        theta = J @ theta; cov = J @ f.cov @ J.T
    else:
        cov = f.cov
    out["belief"] = {"weekday_mean": mu7.tolist(), "nb_size": float(f.r), "episode_day0_weekday": "Monday",
                     "theta_log_means_and_log_size": theta.tolist(), "theta_cov": np.asarray(cov).tolist(),
                     "se_log_size": f.se_log_r, "converged": f.converged}
    # --- diagnostics on held-out blocks (NOT used for fitting) ---------------
    Xte = Xs[sl["test"]]
    out["diagnostics"] = {
        "test_loglik_per_day_fitted": heldout_loglik(f, y[sl["test"]], Xte) / (n - ntr - nva),
        "test_mean_actual": float(y[sl["test"]].mean()),
        "test_mean_predicted": float(f.mean(Xte).mean()),
        "val_mean_actual": float(y[sl["val"]].mean()),
        "pit_hist_test_10bins": np.histogram(randomized_pit(f, y[sl["test"]], Xte), bins=10, range=(0, 1))[0].tolist(),
        "pit_hist_trainval_10bins": np.histogram(randomized_pit(f, y[tv], Xs[tv]), bins=10, range=(0, 1))[0].tolist(),
        "lag1_autocorr_resid_trainval": float(np.corrcoef((y[tv] - f.mean(Xs[tv]))[1:], (y[tv] - f.mean(Xs[tv]))[:-1])[0, 1]),
        "weekday_ratio_to_mean": (mu7 / mu7.mean()).tolist(),
    }
    f_test = fit_count_model(y[sl["test"]], Xte, family="nb", with_se=False)
    out["diagnostics"]["test_loglik_per_day_oracle_refit_on_test"] = f_test.loglik / (n - ntr - nva)
    # --- sensitivity: drop zero-sales days (possible stockouts) ------------------
    keep = np.zeros(n, bool); keep[tv] = True; keep &= y > 0
    g = fit_count_model(y[keep], Xs[keep], family="nb", with_se=False)
    out["sensitivity_drop_zero_days"] = {"mean_overall": float((np.exp(g.beta) if best == "B_weekday" else np.exp(g.beta[0]) * np.ones(7)).mean()),
                                         "base_mean_overall": float(mu7.mean()), "dropped_days": int((y[tv] == 0).sum()), "nb_size": float(g.r)}
    # --- historical replay windows from the TEST block (episode day 0 = Monday) --------
    t0 = sl["test"].start
    first_mon = t0 + int((7 - wd[t0]) % 7)
    wins = [list(map(int, y[s:s + 90])) for s in range(first_mon, n - 89, 7)]
    out["replay_windows_test"] = {"stride_days": 7, "n_windows": len(wins), "windows": wins,
                                  "note": "overlapping windows (stride 7); not independent"}
    p = Path("data/empirical/params"); p.mkdir(parents=True, exist_ok=True)
    fn = p / f"{item}__{store}.json"; fn.write_text(json.dumps(out, indent=1))
    print(fn, "chosen", best, "means", np.round(mu7, 2).tolist(), "size", round(f.r, 2))
    print("val loglik", {k: round(v["val_loglik"], 1) for k, v in cand.items()})
    print("block means", {k: round(v, 2) for k, v in out["block_means"].items()}, "windows", len(wins))
    print("diag", {k: v for k, v in out["diagnostics"].items() if k not in ("weekday_ratio_to_mean",)})
    print("drop-zero sens", out["sensitivity_drop_zero_days"])


if __name__ == "__main__":
    main(*sys.argv[1:])
