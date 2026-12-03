
import numpy as np


def generate_rf_data(
    num_episodes=500,
    horizon=90,
    demand_lambda=20,
    seed=123
):
    rng = np.random.default_rng(seed)

    X = []
    y = []

    for episode in range(num_episodes):

        # Independent 90-day demand sequence
        demands = rng.poisson(
            lam=demand_lambda,
            size=horizon
        )

        # Build supervised examples
        for t in range(7, horizon):

            # Seven most recent demands
            features = demands[t-7:t]

            # Today's demand is the target
            target = demands[t]

            X.append(features)
            y.append(target)

    return (
        np.asarray(X, dtype=np.float32),
        np.asarray(y, dtype=np.float32)
    )


if __name__ == "__main__":
    X, y = generate_rf_data()

    print("Feature shape:", X.shape)
    print("Target shape:", y.shape)

    print("First X:", X[0])
    print("First y:", y[0])

    assert X.shape == (41500, 7)
    assert y.shape == (41500,)

    print("RF DATA GENERATION TEST PASSED")
