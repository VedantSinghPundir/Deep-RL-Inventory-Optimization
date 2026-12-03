from environment.inventory_env import InventoryEnv

env = InventoryEnv()

obs, info = env.reset(seed=42)

print("Observation:", obs)
print("Observation shape:", obs.shape)
print("Observation dtype:", obs.dtype)
print("Observation valid:", env.observation_space.contains(obs))

assert obs.shape == (12,)
assert env.observation_space.contains(obs)
assert env.day == 0
assert env.inventory == 40
assert env.pending_order == 0

print("RESET TEST PASSED")


from environment.inventory_env import InventoryEnv

env = InventoryEnv()
obs, info = env.reset(seed=42)

total_reward = 0.0
days = 0

while True:
    action = 20  # Fixed ordering policy for testing

    obs, reward, terminated, truncated, info = env.step(action)

    total_reward += reward
    days += 1

    if days <= 5 or days >= 88:
        print(
            f"Day {days-1:02d} | "
            f"Demand={info['demand']:2d} | "
            f"Sales={info['sales']:2d} | "
            f"Unmet={info['unmet']:2d} | "
            f"EndInv={info['end_inventory']:2d} | "
            f"Order={info['executed_order']:2d} | "
            f"Reward={reward:.2f}"
        )

    if terminated or truncated:
        break

assert days == 90
assert terminated is True
assert truncated is False
assert env.observation_space.contains(obs)
assert env.pending_order == 0

print(f"\nEpisode length: {days}")
print(f"Total reward: {total_reward:.2f}")
print("90-DAY EPISODE TEST PASSED")


from gymnasium.utils.env_checker import check_env

env = InventoryEnv()

check_env(env, skip_render_check=True)

print("GYMNASIUM ENVIRONMENT CHECK PASSED")

# Test 2 — Verify reproducibility

env1 = InventoryEnv()
env2 = InventoryEnv()

obs1, _ = env1.reset(seed=42)
obs2, _ = env2.reset(seed=42)

import numpy as np

assert np.array_equal(obs1, obs2)

for day in range(90):
    action = 20

    next_obs1, reward1, terminated1, truncated1, info1 = env1.step(action)
    next_obs2, reward2, terminated2, truncated2, info2 = env2.step(action)

    assert np.array_equal(next_obs1, next_obs2)
    assert reward1 == reward2
    assert info1 == info2
    assert terminated1 == terminated2
    assert truncated1 == truncated2

print("REPRODUCIBILITY TEST PASSED")

# Test 3 — Confirm no stepping after termination
env = InventoryEnv()
env.reset(seed=42)

for _ in range(90):
    obs, reward, terminated, truncated, info = env.step(20)

assert terminated is True
assert truncated is False

try:
    env.step(20)
    raise AssertionError("Environment allowed stepping after termination!")
except RuntimeError:
    print("TERMINATION SAFETY TEST PASSED")


# # Deterministic integration test
# env = InventoryEnv()

# demands = [18, 23, 15, 27, 19] + [20] * 85
# actions = [20, 25, 10, 30, 15]

# env.reset(
#     seed=42,
#     options={"fixed_demands": demands}
# )

# # The historical five-day example begins with
# # 25 inventory units, not our default 40.
# env.inventory = 25
# env.pending_order = 0

# expected_rewards = [143.5, -217.5, 197.5, 237.5, 97.5]
# expected_next_inventory = [7, 20, 30, 13, 30]

# for t in range(5):
#     obs, reward, terminated, truncated, info = env.step(actions[t])

#     assert env.inventory == expected_next_inventory[t]
#     assert not terminated
#     assert not truncated

#     print(
#         f"Day {t}: "
#         f"Demand={info['demand']}, "
#         f"Inventory={env.inventory}, "
#         f"Reward={reward:.2f}"
#     )

# print("DETERMINISTIC INTEGRATION TEST PASSED")

# expected_rewards = [156.5, -190.0, 197.5, 238.5, 80.0]
# expected_next_inventory = [7, 20, 30, 13, 30]

# for t in range(5):
#     obs, reward, terminated, truncated, info = env.step(actions[t])

#     assert env.inventory == expected_next_inventory[t]
#     assert np.isclose(reward, expected_rewards[t])
#     assert info["demand"] == demands[t]
#     assert not terminated
#     assert not truncated

# print("INVENTORY AND REWARD TEST PASSED")

# ==========================================
# Deterministic Inventory Integration Test
# ==========================================

env = InventoryEnv()

demands = [18, 23, 15, 27, 19] + [20] * 85
actions = [20, 25, 10, 30, 15]

env.reset(
    seed=42,
    options={"fixed_demands": demands}
)

# Match the historical manual calculation
env.inventory = 25
env.pending_order = 0

expected_rewards = [156.5, -190.0, 197.5, 238.5, 80.0]
expected_next_inventory = [7, 20, 30, 13, 30]
expected_next_pipeline = [20, 25, 10, 30, 15]

total_reward = 0.0

for t in range(5):
    obs, reward, terminated, truncated, info = env.step(actions[t])

    assert env.inventory == expected_next_inventory[t], (
        f"Day {t}: incorrect inventory"
    )

    assert env.pending_order == expected_next_pipeline[t], (
        f"Day {t}: incorrect pending order"
    )

    assert np.isclose(reward, expected_rewards[t]), (
        f"Day {t}: incorrect reward"
    )

    assert info["demand"] == demands[t]
    assert not terminated
    assert not truncated

    total_reward += reward

    print(
        f"Day {t}: "
        f"Demand={info['demand']}, "
        f"Inventory={env.inventory}, "
        f"Reward={reward:.2f}"
    )

assert np.isclose(total_reward, 482.5)

print(f"Total reward: {total_reward:.2f}")
print("DETERMINISTIC INTEGRATION TEST PASSED")
