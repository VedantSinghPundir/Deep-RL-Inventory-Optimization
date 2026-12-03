
from baselines.base_stock import base_stock_policy

assert base_stock_policy(20, 10, 50) == 20
assert base_stock_policy(40, 20, 50) == 0
assert base_stock_policy(5, 5, 50) == 40
assert base_stock_policy(30, 0, 40) == 10

print("BASE-STOCK POLICY TEST PASSED")
