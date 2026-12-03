from configs import experiment as cfg
from environment.inventory_env import InventoryEnv
from common.seeds import check_rl_train_seed, forbid_final, overlaps, parse_seeds


def test_costs_and_spec_match_environment():
    env = InventoryEnv()
    assert env.selling_price == cfg.COSTS["selling_price"]
    assert env.order_cost == cfg.COSTS["order_cost"]
    assert env.holding_cost == cfg.COSTS["holding_cost"]
    assert env.shortage_cost == cfg.COSTS["shortage_cost"]
    assert env.horizon == cfg.HORIZON
    assert env.lead_time == cfg.LEAD_TIME
    assert env.initial_inventory == cfg.INITIAL_INVENTORY
    assert env.action_space.n == cfg.MAX_ORDER + 1


def test_seed_ranges_are_disjoint():
    items = sorted(cfg.SEED_RANGES.items(), key=lambda kv: kv[1][0])
    for (n1, (lo1, hi1)), (n2, (lo2, hi2)) in zip(items, items[1:]):
        assert hi1 < lo2, f"{n1} overlaps {n2}"


def test_rl_training_seeds_cannot_collide_with_reserved_ranges():
    assert max(cfg.RL_TRAIN_SEEDS) + cfg.N_ENVS <= min(lo for lo, _ in cfg.SEED_RANGES.values())


def test_final_seed_guard():
    assert overlaps(parse_seeds("final_test"), "final_test")
    assert not overlaps(parse_seeds("checkpoint_selection"), "final_test")
    try:
        forbid_final(range(4100, 4110), "test")
    except ValueError:
        pass
    else:
        raise AssertionError("final seeds must be refused")
    try:
        check_rl_train_seed(4000)
    except ValueError:
        pass
    else:
        raise AssertionError("large RL train seed must be refused")


def test_config_hash_is_stable():
    assert cfg.config_hash() == cfg.config_hash()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
