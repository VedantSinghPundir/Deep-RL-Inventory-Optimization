
import joblib

from baselines.rf_policy import rf_inventory_policy

model = joblib.load("models/rf_stationary.joblib")

history = [18, 23, 15, 27, 19, 20, 22]

action = rf_inventory_policy(
    model=model,
    demand_history=history,
    inventory=30,
    pending_order=10,
    safety_stock=10
)

print("RF suggested order:", action)

assert isinstance(action, int)
assert 0 <= action <= 40

print("RF POLICY TEST PASSED")
