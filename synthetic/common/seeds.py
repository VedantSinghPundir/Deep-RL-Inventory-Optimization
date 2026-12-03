"""Guards that keep the reserved final-test seeds from being used by accident."""

from configs.experiment import SEED_RANGES, MAX_RL_TRAIN_SEED


def parse_seeds(spec):
    """'5000-5099' -> range(5000, 5100); a named range from the config also works."""
    if spec in SEED_RANGES:
        lo, hi = SEED_RANGES[spec]
        return range(lo, hi + 1)
    if "-" in spec:
        lo, hi = spec.split("-")
        return range(int(lo), int(hi) + 1)
    return range(int(spec), int(spec) + 1)


def overlaps(seeds, name):
    lo, hi = SEED_RANGES[name]
    seeds = list(seeds)
    return any(lo <= s <= hi for s in seeds)


def forbid_final(seeds, purpose):
    """Call from any script that tunes, selects or explores."""
    if overlaps(seeds, "final_test"):
        raise ValueError(
            f"Refusing to use final-test seeds (4000-4199) for {purpose}. "
            "Those seeds are reserved for the single frozen final evaluation."
        )


def check_rl_train_seed(seed):
    if not (0 <= seed <= MAX_RL_TRAIN_SEED):
        raise ValueError(
            f"RL training seed must be in [0, {MAX_RL_TRAIN_SEED}] so the first "
            "training episode cannot collide with a reserved evaluation range."
        )
