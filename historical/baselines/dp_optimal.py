"""
Exact dynamic programming reference (Stage 1).

State at the start of day t:  (on-hand inventory, order already in transit, t).
Action: order quantity 0..40 (forced to 0 when it could not arrive before the
episode ends, exactly like environment/inventory_env.py).
Transition within a day:  demand D ~ known pmf -> sales = min(inv, D),
unmet = max(D - inv, 0), remaining = inv - sales; reward =
  price*sales - order_cost*q - holding_cost*remaining - shortage_cost*unmet;
next state = (remaining + pending, q, t+1).  V_H = 0 (no salvage value).

Exact optimum is available for:
  "stationary"     Poisson(20)
  "overdispersed"  NegBin(10, 1/3)  (mean 20, variance 60)
  "seasonal"       Poisson(20 + 6 sin(2 pi t / 30)), known wave, NO shock

The seasonal + shock scenario has a hidden, randomly timed shock, so a state
(inventory, pipeline, day) is not Markov for it and no exact optimum is
computed. The "seasonal" table can still be run in that scenario as an
informal reference ("DP that ignores the shock"); it is not optimal there.

Run:  python -m baselines.dp_optimal
"""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import nbinom, poisson

from configs import experiment as cfg

DEFAULT_IMAX = 160   # inventory cap for the table (inventory position rarely exceeds ~110)
DEFAULT_DMAX = 140   # demand support cap; tail mass beyond it is < 1e-12


# ---------------------------------------------------------------------------
# Demand pmfs
# ---------------------------------------------------------------------------
def seasonal_rate(t):
    return max(
        0.01,
        cfg.SEASONAL_BASE
        + cfg.SEASONAL_AMPLITUDE * np.sin(2 * np.pi * t / cfg.SEASONAL_PERIOD),
    )


def make_pmf_fn(kind, dmax=DEFAULT_DMAX):
    """Return pmf_fn(t) -> array over demand 0..dmax (renormalised)."""
    d = np.arange(dmax + 1)
    cache = {}

    def _norm(p):
        return p / p.sum()

    if kind == "stationary":
        p = _norm(poisson.pmf(d, cfg.POISSON_MEAN))
        return lambda t: p
    if kind == "overdispersed":
        p = _norm(nbinom.pmf(d, cfg.NEGBIN_N, cfg.NEGBIN_P))
        return lambda t: p
    if kind == "seasonal":
        def fn(t):
            if t not in cache:
                cache[t] = _norm(poisson.pmf(d, seasonal_rate(t)))
            return cache[t]
        return fn
    if kind == "empirical":
        from environment import empirical_demand
        def fn(t):
            k = t % 7
            if k not in cache:
                cache[k] = empirical_demand.belief_pmf(t, dmax)
            return cache[k]
        return fn
    raise ValueError(f"No exact DP for kind '{kind}'")


# ---------------------------------------------------------------------------
# One-day expected reward and inventory transition
# ---------------------------------------------------------------------------
def day_model(pmf, imax, costs=None):
    """
    R[i]    expected (revenue - holding - shortage) from selling out of i units
    T[i,r]  probability that i units become r units remaining after demand
    (order cost is added separately because it depends on the action).
    """
    c = costs or cfg.COSTS
    d = np.arange(len(pmf))
    n = imax + 1
    R = np.zeros(n)
    T = np.zeros((n, n))
    for i in range(n):
        sales = np.minimum(i, d)
        unmet = np.maximum(d - i, 0)
        rem = np.maximum(i - d, 0)
        R[i] = np.sum(
            pmf * (c["selling_price"] * sales
                   - c["shortage_cost"] * unmet
                   - c["holding_cost"] * rem)
        )
        np.add.at(T[i], rem, pmf)
    return R, T


def make_model_fn(pmf_fn, imax=DEFAULT_IMAX, costs=None):
    """Memoised t -> (R, T). Reuse one of these across many exact evaluations of the
    same demand kind: the one-day matrices are then built once, not once per policy."""
    cache = {}

    def model_fn(t):
        pmf = pmf_fn(t)
        key = id(pmf)
        if key not in cache:
            cache[key] = (pmf, day_model(pmf, imax, costs))   # keep pmf alive: id stays valid
        return cache[key][1]

    return model_fn


# ---------------------------------------------------------------------------
# Backward induction (optimal) / exact policy evaluation
# ---------------------------------------------------------------------------
def _backward(pmf_fn, policy_fn=None, horizon=cfg.HORIZON, lead_time=cfg.LEAD_TIME,
              imax=DEFAULT_IMAX, amax=cfg.MAX_ORDER, costs=None,
              initial_inventory=cfg.INITIAL_INVENTORY, want_table=True, model_fn=None):
    """
    policy_fn=None  -> optimal control (maximise); returns value and table.
    policy_fn(t, inv, pend) -> actions (vectorised over numpy grids) -> exact
    expected value of that fixed policy.
    """
    c = costs or cfg.COSTS
    n = imax + 1
    V = np.zeros((n, amax + 1))
    table = np.zeros((horizon, n, amax + 1), dtype=np.int16) if want_table else None
    inv_grid = np.arange(n)[:, None]
    pend_grid = np.arange(amax + 1)[None, :]
    if model_fn is None:
        model_fn = make_model_fn(pmf_fn, imax, c)

    for t in range(horizon - 1, -1, -1):
        R, T = model_fn(t)

        allowed = (t + lead_time) < horizon
        acts = np.arange(amax + 1) if allowed else np.array([0])
        Q = np.empty((n, amax + 1, len(acts)))
        for pend in range(amax + 1):
            nxt_inv = np.minimum(np.arange(n) + pend, imax)   # remaining r -> r + pend
            Vn = V[nxt_inv][:, acts]                          # (r, a): next pend = a
            Q[:, pend, :] = R[:, None] - c["order_cost"] * acts[None, :] + T @ Vn

        if policy_fn is None:
            best = Q.argmax(axis=2)
            V = np.take_along_axis(Q, best[..., None], axis=2)[..., 0]
            if want_table:
                table[t] = acts[best]
        else:
            a = np.clip(policy_fn(t, inv_grid, pend_grid), 0, amax).astype(int)
            a = np.array(np.broadcast_to(a, (n, amax + 1)))
            if not allowed:
                a = np.zeros_like(a)      # forced 0; Q has a single column
                idx = np.zeros_like(a)
            else:
                idx = a                   # acts = arange(amax+1), so action == column
            V = np.take_along_axis(Q, idx[..., None], axis=2)[..., 0]
            if want_table:
                table[t] = a
    return float(V[initial_inventory, 0]), table


@dataclass
class DPResult:
    kind: str
    value: float
    table: np.ndarray      # (horizon, imax+1, amax+1) optimal order quantities
    horizon: int = cfg.HORIZON

    def action(self, day, inventory, pending):
        d = min(int(day), self.table.shape[0] - 1)
        i = min(int(inventory), self.table.shape[1] - 1)
        p = min(int(pending), self.table.shape[2] - 1)
        return int(self.table[d, i, p])

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path, kind=self.kind, value=self.value,
                            table=self.table.astype(np.int8), horizon=self.horizon)

    @staticmethod
    def load(path):
        z = np.load(path, allow_pickle=False)
        return DPResult(str(z["kind"]), float(z["value"]),
                        z["table"].astype(np.int16), int(z["horizon"]))


def solve_dp(kind, **kwargs):
    """Optimal value and policy table for a demand kind."""
    dmax = kwargs.pop("dmax", DEFAULT_DMAX)
    value, table = _backward(make_pmf_fn(kind, dmax), None, **kwargs)
    return DPResult(kind, value, table, kwargs.get("horizon", cfg.HORIZON))


def evaluate_policy_exact(kind, policy_fn, **kwargs):
    """Exact expected 90-day reward of a fixed policy under the true demand law."""
    dmax = kwargs.pop("dmax", DEFAULT_DMAX)
    value, _ = _backward(make_pmf_fn(kind, dmax), policy_fn, want_table=False, **kwargs)
    return value


# ---------------------------------------------------------------------------
# Reference policies in vectorised form (for exact evaluation)
# ---------------------------------------------------------------------------
def static_base_stock_fn(B):
    return lambda t, inv, pend: np.clip(B - inv - pend, 0, cfg.MAX_ORDER)


def constant_order_fn(q):
    return lambda t, inv, pend: np.full(np.broadcast(inv, pend).shape, q)


# ---------------------------------------------------------------------------
# Stage 1 command line
# ---------------------------------------------------------------------------
def main():
    from baselines.time_aware_base_stock import time_aware_fn

    ap = argparse.ArgumentParser()
    ap.add_argument("--kinds", nargs="+", default=["stationary", "seasonal", "overdispersed"])
    ap.add_argument("--model-dir", default="models/dp")
    ap.add_argument("--out", default="results/dp_reference.csv")
    ap.add_argument("--fast", action="store_true", help="coarser time-aware grid")
    args = ap.parse_args()

    rows = []
    for kind in args.kinds:
        print(f"\n=== {kind} ===")
        mf = make_model_fn(make_pmf_fn(kind))            # built once, reused for every evaluation
        res = solve_dp(kind, model_fn=mf)
        res.save(Path(args.model_dir) / f"dp_{kind}.npz")
        print(f"DP optimum (exact expected 90-day reward): {res.value:.2f}")
        rows.append((kind, "dp_optimal", "", res.value))

        best_b = max(
            ((B, evaluate_policy_exact(kind, static_base_stock_fn(B), model_fn=mf))
             for B in cfg.STATIC_B_GRID),
            key=lambda x: x[1],
        )
        print(f"best static base-stock: B={best_b[0]}  value={best_b[1]:.2f}  "
              f"gap={(res.value - best_b[1]) / res.value:.3%}")
        rows.append((kind, "static_base_stock", f"B={best_b[0]}", best_b[1]))

        a20 = evaluate_policy_exact(kind, constant_order_fn(20), model_fn=mf)
        rows.append((kind, "always_order_20", "", a20))
        print(f"always order 20: {a20:.2f}")

        s_grid = cfg.TIME_AWARE_S_GRID[::2] if args.fast else cfg.TIME_AWARE_S_GRID
        best_ta = None
        for S in s_grid:
            for start in cfg.TIME_AWARE_TAPER_START_GRID:
                slopes = [0.0] if start >= cfg.HORIZON else cfg.TIME_AWARE_TAPER_SLOPE_GRID
                for slope in slopes:
                    params = {"S": S, "taper_start": start, "taper_slope": slope}
                    v = evaluate_policy_exact(kind, time_aware_fn(kind, params), model_fn=mf)
                    if best_ta is None or v > best_ta[1]:
                        best_ta = (params, v)
        print(f"best time-aware base-stock: {best_ta[0]}  value={best_ta[1]:.2f}  "
              f"gap={(res.value - best_ta[1]) / res.value:.3%}")
        rows.append((kind, "time_aware_base_stock", str(best_ta[0]), best_ta[1]))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    opt = {k: v for k, p, _, v in rows if p == "dp_optimal"}
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "policy", "params", "exact_expected_reward", "gap_to_dp_pct"])
        for kind, pol, params, v in rows:
            w.writerow([kind, pol, params, f"{v:.2f}", f"{100 * (opt[kind] - v) / opt[kind]:.3f}"])
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
