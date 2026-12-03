"""Pilot profile of the 200-series FRN-50K extract (third-party repo). NON-REPRESENTATIVE; units unverified."""
import sqlite3, sys, json, numpy as np, pandas as pd
db = sys.argv[1]
c = sqlite3.connect(db)
d = pd.read_sql("select * from fact_daily_sales", c)
out = {"rows": len(d), "series": d.series_id.nunique(), "days_per_series": d.groupby("series_id").size().describe().to_dict()}
out["sales_mean"] = d.sales.mean(); out["sales_median"] = d.sales.median(); out["sales_max"] = d.sales.max()
out["share_exact_zero"] = float((d.sales == 0).mean())
out["share_integer_valued"] = float((np.abs(d.sales - d.sales.round()) < 1e-9).mean())
out["share_days_with_stockout_hours"] = float((d.stockout_hours > 0).mean())
out["share_days_stockout_ge8h"] = float((d.stockout_hours >= 8).mean())
# per-series smallest positive increment (lattice) -> detects normalisation
lat = d[d.sales > 0].groupby("series_id").sales.apply(lambda s: np.min(np.diff(np.unique(s.round(6)))) if s.nunique() > 1 else np.nan)
out["lattice_step_quantiles"] = lat.quantile([0, .25, .5, .75, 1]).to_dict()
out["mean_sales_uncensored_days"] = float(d[d.stockout_hours == 0].sales.mean())
out["mean_sales_stockout_days"] = float(d[d.stockout_hours > 0].sales.mean())
ps = d.groupby("series_id").sales.agg(["mean", "var"])
out["series_mean_quantiles"] = ps["mean"].quantile([.1, .5, .9]).to_dict()
out["var_to_mean_median"] = float((ps["var"] / ps["mean"]).median())
print(json.dumps(out, indent=2, default=float))
