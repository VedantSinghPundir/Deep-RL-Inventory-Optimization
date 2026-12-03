
import numpy as np


def rf_inventory_policy(
    model,
    demand_history,
    inventory,
    pending_order,
    safety_stock=10,
    coverage_days=3,
    max_order=40
):
    """
    Convert a Random Forest demand forecast
    into an inventory replenishment action.
    """

    # The environment stores newest demand first.
    # The RF model was trained with oldest demand first.
    features = np.array(
        demand_history[::-1],
        dtype=np.float32
    ).reshape(1, -1)

    # Predict nonnegative daily demand
    predicted_demand = max(
        0.0,
        float(model.predict(features)[0])
    )

    # Convert forecast into target inventory position
    target = int(np.ceil(
        coverage_days * predicted_demand + safety_stock
    ))

    inventory_position = inventory + pending_order

    order = np.clip(
        target - inventory_position,
        0,
        max_order
    )

    return int(order)
