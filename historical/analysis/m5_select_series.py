"""
Pre-declared series selection for the empirical-demand extension.

Rule (uses ONLY demand level and data completeness measured on the TRAINING window; never any
policy or RL result):
  1. series must have >= MIN_ACTIVE_DAYS days after the item's first non-zero sale;
  2. chronological split of each series' active period: first 60% train, next 20% validation,
     last 20% test (test statistics are NOT used here);
  3. candidates: train-window mean in [18, 22] and train-window zero-sales share < 2%;
  4. primary = candidate whose train mean is closest to 20 (ties: smaller item_id, store_id);
     backups = next candidates (by the same distance) from stores other than the primary's, one per
     store, up to 3.
Output: data/empirical/selection.json
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

MIN_ACTIVE_DAYS = 1500
TRAIN_FRAC, VAL_FRAC = 0.6, 0.2


def main(m5_dir="data/raw/m5", out="data/empirical/selection.json"):
    s = pd.read_csv(Path(m5_dir) / "sales_train_evaluation.csv")
    cal = pd.read_csv(Path(m5_dir) / "calendar.csv")
    dcols = [c for c in s.columns if c.startswith("d_")]
    D = s[dcols].to_numpy(float)
    first = (D > 0).argmax(1)
    rows = []
    for k in range(len(D)):
        x = D[k, first[k]:]
        n = len(x)
        if n < MIN_ACTIVE_DAYS:
            continue
        ntr = int(n * TRAIN_FRAC)
        tr = x[:ntr]
        rows.append(dict(k=k, item_id=s.item_id[k], store_id=s.store_id[k], active_days=n,
                         first_day=int(first[k]), train_n=ntr, train_mean=tr.mean(),
                         train_vmr=tr.var() / tr.mean(), train_zero_share=float((tr == 0).mean())))
    r = pd.DataFrame(rows)
    cand = r[(r.train_mean >= 18) & (r.train_mean <= 22) & (r.train_zero_share < 0.02)].copy()
    cand["dist"] = (cand.train_mean - 20).abs()
    cand = cand.sort_values(["dist", "item_id", "store_id"]).reset_index(drop=True)
    primary = cand.iloc[0]
    backups = []
    used = {primary.store_id}
    for _, c in cand.iloc[1:].iterrows():
        if c.store_id not in used:
            backups.append(c); used.add(c.store_id)
        if len(backups) == 3:
            break
    pick = lambda c: {k: (v.item() if hasattr(v, "item") else v) for k, v in c.to_dict().items()}
    res = {"rule": __doc__, "min_active_days": MIN_ACTIVE_DAYS, "split": [TRAIN_FRAC, VAL_FRAC, 1 - TRAIN_FRAC - VAL_FRAC],
           "n_series_considered": int(len(r)), "n_candidates": int(len(cand)),
           "primary": pick(primary), "backups": [pick(b) for b in backups],
           "all_candidates": [pick(c) for _, c in cand.iterrows()],
           "calendar_first_date": cal.date.iloc[0]}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res, indent=1))
    print("considered", len(r), "candidates", len(cand))
    print("PRIMARY", res["primary"]["item_id"], res["primary"]["store_id"], round(res["primary"]["train_mean"], 2))
    for b in res["backups"]:
        print("backup ", b["item_id"], b["store_id"], round(b["train_mean"], 2))


if __name__ == "__main__":
    main(*sys.argv[1:])
