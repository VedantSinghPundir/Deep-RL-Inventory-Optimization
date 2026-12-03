def inventory_step(
    inventory,
    pending_order,
    action,
    demand,
    selling_price=10.0,
    order_cost=4.0,
    holding_cost=1.0,
    shortage_cost=6.0,
):
    """
    Perform one day of inventory dynamics.

    Timing convention
    -----------------
    At the moment this function starts:
        1. Today's scheduled delivery has ALREADY arrived.
        2. 'inventory' is therefore available inventory.
        3. 'pending_order' is an older order arriving tomorrow.
        4. The new 'action' placed today arrives in two days.

    Parameters
    ----------
    inventory : int
        Inventory available at today's decision time.

    pending_order : int
        Order already in transit that will arrive tomorrow.

    action : int
        Quantity ordered today.

    demand : int
        Customer demand realized after ordering.

    Returns
    -------
    next_inventory : int
        Inventory available at tomorrow's decision time,
        after tomorrow's scheduled delivery arrives.

    next_pending_order : int
        Today's action, which will still be in transit tomorrow.

    reward : float
        Proposed daily operating reward.

    info : dict
        Useful quantities for debugging and evaluation.
    """

    # ---------------------------------------------------------
    # 1. Validate simple physical constraints
    # ---------------------------------------------------------

    if inventory < 0:
        raise ValueError("Inventory cannot be negative.")

    if pending_order < 0:
        raise ValueError("Pending order cannot be negative.")

    if action < 0 or action > 40:
        raise ValueError("Action must be between 0 and 40.")

    if demand < 0:
        raise ValueError("Demand cannot be negative.")

    # ---------------------------------------------------------
    # 2. Customer demand occurs
    # ---------------------------------------------------------

    sales = min(inventory, demand)

    unmet_demand = demand - sales

    # Lost-sales system:
    # unmet demand disappears rather than becoming backlog.
    end_inventory = inventory - sales

    # ---------------------------------------------------------
    # 3. Compute today's proposed reward
    # ---------------------------------------------------------

    reward = (
        selling_price * sales
        - order_cost * action
        - holding_cost * end_inventory
        - shortage_cost * unmet_demand
    )

    # ---------------------------------------------------------
    # 4. Move to tomorrow
    # ---------------------------------------------------------

    # The previously pending order arrives tomorrow morning.
    next_inventory = end_inventory + pending_order

    # Today's action has NOT arrived tomorrow.
    # It becomes tomorrow's pending order and will arrive
    # at the beginning of the following day.
    next_pending_order = action

    # ---------------------------------------------------------
    # 5. Extra information for debugging
    # ---------------------------------------------------------

    info = {
        "demand": demand,
        "sales": sales,
        "unmet_demand": unmet_demand,
        "end_inventory": end_inventory,
        "order_quantity": action,
        "reward": reward,
    }

    return next_inventory, next_pending_order, reward, info

# ============================================================
# Manual 5-day test
# ============================================================

demands = [18, 23, 15, 27, 19]
actions = [20, 25, 10, 30, 15]

inventory = 25

# No previous order is scheduled to arrive tomorrow initially.
pending_order = 0

total_reward = 0

for day in range(5):

    print(f"\n--- Day {day} ---")

    print(f"Inventory at decision time : {inventory}")
    print(f"Order arriving tomorrow    : {pending_order}")
    print(f"Action                     : {actions[day]}")
    print(f"Demand                     : {demands[day]}")

    inventory, pending_order, reward, info = inventory_step(
        inventory=inventory,
        pending_order=pending_order,
        action=actions[day],
        demand=demands[day],
    )

    total_reward += reward

    print(f"Sales                      : {info['sales']}")
    print(f"Unmet demand               : {info['unmet_demand']}")
    print(f"End-of-day inventory       : {info['end_inventory']}")
    print(f"Reward                     : {reward}")
    print(f"Tomorrow inventory         : {inventory}")
    print(f"Tomorrow pending order     : {pending_order}")


print("\n================================")
print(f"Total 5-day reward: {total_reward}")
print("================================")

expected_inventory = [25, 7, 20, 30, 13]
expected_pending = [0, 20, 25, 10, 30]
expected_rewards = [93.0, -126.0, 105.0, 147.0, 34.0]

inventory = 25
pending_order = 0
total_reward = 0

for day in range(5):

    assert inventory == expected_inventory[day], (
        f"Day {day}: expected inventory "
        f"{expected_inventory[day]}, got {inventory}"
    )

    assert pending_order == expected_pending[day], (
        f"Day {day}: expected pending order "
        f"{expected_pending[day]}, got {pending_order}"
    )

    inventory, pending_order, reward, info = inventory_step(
        inventory=inventory,
        pending_order=pending_order,
        action=actions[day],
        demand=demands[day],
    )

    assert reward == expected_rewards[day], (
        f"Day {day}: expected reward "
        f"{expected_rewards[day]}, got {reward}"
    )

    total_reward += reward

assert total_reward == 253.0

print("All inventory transition tests passed.")