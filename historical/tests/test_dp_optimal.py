import numpy as np

from baselines.dp_optimal import _backward, solve_dp
from configs import experiment as cfg
from environment.inventory_env import InventoryEnv


def brute_force(pmf, horizon, amax, init_inv, costs, lead=2):
    """Independent memoised recursion, written separately from dp_optimal."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def V(t, inv, pend):
        if t == horizon:
            return 0.0
        acts = range(amax + 1) if t + lead < horizon else [0]
        best = -1e18
        for a in acts:
            total = 0.0
            for d, p in enumerate(pmf):
                sales = min(inv, d)
                unmet = max(d - inv, 0)
                rem = inv - sales
                r = (costs["selling_price"] * sales - costs["order_cost"] * a
                     - costs["holding_cost"] * rem - costs["shortage_cost"] * unmet)
                total += p * (r + V(t + 1, rem + pend, a))
            best = max(best, total)
        return best

    return V(0, init_inv, 0)


def test_dp_matches_brute_force_on_tiny_problem():
    pmf = np.array([0.1, 0.4, 0.3, 0.2])
    for horizon, amax, init in [(4, 2, 2), (5, 3, 3)]:
        v, _ = _backward(lambda t: pmf, None, horizon=horizon, amax=amax, imax=15,
                         initial_inventory=init, want_table=False)
        assert abs(v - brute_force(pmf, horizon, amax, init, cfg.COSTS)) < 1e-9


def test_policy_evaluation_matches_dp_for_optimal_policy():
    pmf = np.array([0.1, 0.4, 0.3, 0.2])
    v_opt, table = _backward(lambda t: pmf, None, horizon=5, amax=3, imax=15, initial_inventory=3)

    def pol(t, inv, pend):
        return table[t][np.minimum(inv, 15), np.minimum(pend, 3)]

    v_pol, _ = _backward(lambda t: pmf, pol, horizon=5, amax=3, imax=15,
                         initial_inventory=3, want_table=False)
    assert abs(v_opt - v_pol) < 1e-9


def _simulate(kind, act_fn, seeds):
    scenario = {"stationary": "stationary", "overdispersed": "overdispersed",
                "seasonal": "seasonal_shock"}[kind]
    rewards = []
    for s in seeds:
        env = InventoryEnv(demand_scenario=scenario)
        env.reset(seed=s)
        total = 0.0
        for _ in range(cfg.HORIZON):
            _, r, *_ = env.step(act_fn(env))
            total += r
        rewards.append(total)
    return np.mean(rewards), np.std(rewards, ddof=1) / np.sqrt(len(rewards))


def test_exact_values_agree_with_real_environment_simulation():
    seeds = range(90_000, 90_800)       # far from every reserved range
    res = solve_dp("stationary")
    m, se = _simulate("stationary", lambda e: res.action(e.day, e.inventory, e.pending_order), seeds)
    assert abs(m - res.value) < 4 * se + 1.0, (m, res.value, se)

def test_known_reference_values():
    # Values reproduced independently of the project code earlier in the review.
    assert abs(solve_dp("stationary").value - 17553.6) < 0.5
    assert abs(solve_dp("seasonal").value - 17551.7) < 0.5


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
