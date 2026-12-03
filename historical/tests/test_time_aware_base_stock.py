import numpy as np

from baselines.time_aware_base_stock import expected_rate, target_level, time_aware_order
from configs import experiment as cfg


def test_stationary_target_is_three_days_plus_safety():
    p = {"S": 12, "taper_start": 90, "taper_slope": 0.0}
    assert target_level("stationary", 10, p) == 60 + 12
    assert target_level("overdispersed", 10, p) == 60 + 12


def test_seasonal_target_follows_the_wave():
    p = {"S": 10, "taper_start": 90, "taper_slope": 0.0}
    # Peak of the wave (day 7.5) should need a higher target than the trough (day 22.5).
    assert target_level("seasonal_shock", 6, p) > target_level("seasonal_shock", 21, p)
    manual = sum(expected_rate("seasonal_shock", 5 + k) for k in range(3)) + 10
    assert abs(target_level("seasonal_shock", 5, p) - manual) < 1e-9


def test_taper_lowers_target_only_after_start():
    p = {"S": 12, "taper_start": 70, "taper_slope": 2.0}
    base = {"S": 12, "taper_start": 90, "taper_slope": 0.0}
    assert target_level("stationary", 60, p) == target_level("stationary", 60, base)
    assert target_level("stationary", 80, p) < target_level("stationary", 80, base)


def test_order_is_clipped_and_uses_inventory_position():
    p = {"S": 12, "taper_start": 90, "taper_slope": 0.0}
    assert time_aware_order("stationary", 10, 0, 0, p) == cfg.MAX_ORDER
    assert time_aware_order("stationary", 10, 100, 0, p) == 0
    assert time_aware_order("stationary", 10, 40, 12, p) == 72 - 52


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
