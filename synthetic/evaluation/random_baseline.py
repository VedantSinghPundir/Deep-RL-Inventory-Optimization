"""
Random-policy floor for the report (the course guide asks every project to include one).

Orders a uniformly random quantity 0..40 every day. Evaluated on the DEVELOPMENT seeds
(5000-5099) only: the final-test seeds were already used once and are not touched here.
This is a separate script on purpose, so the frozen evaluation code is unchanged.

    python -m evaluation.random_baseline          # writes results/dev/random_baseline.csv
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common.seeds import forbid_final
from configs import experiment as cfg
from evaluation.evaluate_policies import run_episode


class RandomOrders:
    """Uniform random order quantity; one reproducible stream per demand seed."""
    name = "random_policy"
    params = {"distribution": "uniform integer 0..40"}

    def __init__(self):
        self._rng = None

    def begin_episode(self, demands):
        # The demand path is only used to key the random stream; orders never depend on it.
        self._rng = np.random.default_rng(int(np.asarray(demands).sum()) + 12345)

    def act(self, obs, env):
        return int(self._rng.integers(0, cfg.MAX_ORDER + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/dev/random_baseline.csv")
    args = ap.parse_args()

    seeds = cfg.seed_range("checkpoint_selection")
    forbid_final(seeds, "random baseline")
    rows = []
    for sc in cfg.SCENARIOS:
        pol = RandomOrders()
        for s in seeds:
            r = run_episode(pol, sc, s)
            rows.append({"scenario": sc, "policy": pol.name, "demand_seed": s, **r})
        d = pd.DataFrame([x for x in rows if x["scenario"] == sc])
        m = d.reward.mean()
        h = 1.96 * d.reward.std(ddof=1) / np.sqrt(len(d))
        print(f"{sc:15s} random policy: mean reward {m:9.1f} +/- {h:6.1f} "
              f"(fill rate {d.fill_rate.mean():.3f}, avg inventory {d.avg_inventory.mean():.1f})")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
