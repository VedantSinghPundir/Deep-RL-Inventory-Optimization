def step(I, p, D, q, v=10, c=4, h=1, b=6):
    S = min(I, D)
    U = max(0, D - I)
    H = I - S
    r = v*S - c*q - h*H - b*U
    return H + p, q, r          # next inventory, next pipeline, reward

# I, p, total = 25, 0, 0
# for D, q in zip([18, 23, 15, 27, 19], [20, 25, 10, 30, 15]):
#     I, p, r = step(I, p, D, q)
#     total += r
# print("total reward:", total)
# assert total == 253
# print("PASS")

I, p, total = 25, 0, 0

demands = [18, 23, 15, 27, 19]
orders = [20, 25, 10, 30, 15]

for day, (D, q) in enumerate(zip(demands, orders)):
    next_I, next_p, r = step(I, p, D, q)

    print(
        f"Day {day}: "
        f"I={I}, p={p}, D={D}, q={q} | "
        f"next_I={next_I}, next_p={next_p}, reward={r}"
    )

    I, p = next_I, next_p
    total += r

assert total == 253
print("PASS")


# Test A: Zero demand
next_I, next_p, r = step(I=20, p=5, D=0, q=10)

assert next_I == 25
assert next_p == 10
assert r == -60
print("Test A passed: Zero demand")


# Test B: Demand exceeds inventory
next_I, next_p, r = step(I=10, p=8, D=25, q=5)

assert next_I == 8
assert next_p == 5
assert r == -10
print("Test B passed: Stockout")


# Test C: Two-day delivery delay
I, p = 0, 0

I, p, _ = step(I, p, D=0, q=20)
assert (I, p) == (0, 20)

I, p, _ = step(I, p, D=0, q=0)
assert (I, p) == (20, 0)

print("Test C passed: Lead time")


def step_with_horizon(I, p, D, q, t, T=90, L=2):
    # Restrict orders that cannot arrive before episode end
    executed_q = q if t + L < T else 0

    # Reuse our previously tested transition function
    next_I, next_p, reward = step(I, p, D, executed_q)

    return next_I, next_p, reward, executed_q


# Test D: Order allowed on day 87
next_I, next_p, r, executed_q = step_with_horizon(
    I=20, p=0, D=10, q=15, t=87
)

assert executed_q == 15
assert next_p == 15
print("Test D passed: Order allowed on day 87")


# Test E: Order blocked on day 88
next_I, next_p, r, executed_q = step_with_horizon(
    I=20, p=0, D=10, q=15, t=88
)

assert executed_q == 0
assert next_p == 0
assert r == 90
print("Test E passed: Order blocked on day 88")


# Test F: Order blocked on day 89
next_I, next_p, r, executed_q = step_with_horizon(
    I=20, p=0, D=10, q=15, t=89
)

assert executed_q == 0
assert next_p == 0
assert r == 90
print("Test F passed: Order blocked on day 89")