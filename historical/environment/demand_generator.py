
import numpy as np


def generate_demand(
    scenario,
    horizon=90,
    seed=42
):
    """
    Generate one complete demand sequence.

    Parameters
    ----------
    scenario : str
        "stationary", "overdispersed", or "seasonal_shock"

    horizon : int
        Number of days in the episode.

    seed : int
        Random seed for reproducibility.

    Returns
    -------
    np.ndarray
        Integer daily demand values.
    """

    rng = np.random.default_rng(seed)

    if scenario == "stationary":
        demands = rng.poisson(
            lam=20,
            size=horizon
        )

    elif scenario == "overdispersed":
        demands = rng.negative_binomial(
            n=10,
            p=1 / 3,
            size=horizon
        )

    elif scenario == "seasonal_shock":
        days = np.arange(horizon)

        # Periodic seasonal demand
        rates = 20 + 6 * np.sin(
            2 * np.pi * days / 30
        )

        # One unannounced temporary positive shock
        shock = np.zeros(horizon)

        shock_start = int(
            rng.integers(15, 71)
        )

        shock_end = min(
            shock_start + 5,
            horizon
        )

        shock[shock_start:shock_end] = 12

        rates = np.maximum(
            0.01,
            rates + shock
        )

        demands = rng.poisson(
            lam=rates
        )

    elif scenario == "empirical":
        from environment import empirical_demand
        demands = empirical_demand.generate(horizon, seed)

    else:
        raise ValueError(
            f"Unknown demand scenario: {scenario}"
        )

    return np.asarray(demands, dtype=np.int64)
