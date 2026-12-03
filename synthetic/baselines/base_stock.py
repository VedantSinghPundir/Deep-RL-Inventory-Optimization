
def base_stock_policy(inventory, pending_order, B, max_order=40):
    """
    Base-stock inventory ordering policy.

    Parameters
    ----------
    inventory : int
        Available inventory at decision time.
    pending_order : int
        Order arriving tomorrow.
    B : int
        Target inventory position.
    max_order : int
        Maximum allowed daily order quantity.

    Returns
    -------
    int
        Order quantity between 0 and max_order.
    """

    inventory_position = inventory + pending_order

    order = B - inventory_position

    order = max(0, min(max_order, order))

    return int(order)
