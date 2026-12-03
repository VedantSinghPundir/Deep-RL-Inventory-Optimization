
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from training.generate_rf_data import generate_rf_data


# 1. Generate separate training and validation datasets
X_train, y_train = generate_rf_data(
    num_episodes=500,
    seed=123
)

X_val, y_val = generate_rf_data(
    num_episodes=100,
    seed=456
)

print("Training samples:", len(X_train))
print("Validation samples:", len(X_val))


# 2. Train Random Forest
rf = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1
)

rf.fit(X_train, y_train)


# 3. Generate predictions
rf_predictions = rf.predict(X_val)

constant_predictions = np.full(
    shape=len(y_val),
    fill_value=20.0
)


# 4. Calculate forecasting metrics
def evaluate_forecast(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    return mae, rmse


rf_mae, rf_rmse = evaluate_forecast(y_val, rf_predictions)

constant_mae, constant_rmse = evaluate_forecast(
    y_val, constant_predictions
)


# 5. Display results
print("\nFORECAST COMPARISON")
print(f"{'Model':<20} {'MAE':>10} {'RMSE':>10}")

print(
    f"{'Constant Mean (20)':<20} "
    f"{constant_mae:>10.4f} "
    f"{constant_rmse:>10.4f}"
)

print(
    f"{'Random Forest':<20} "
    f"{rf_mae:>10.4f} "
    f"{rf_rmse:>10.4f}"
)

print("\nRF TRAINING AND VALIDATION COMPLETED")


import joblib
from pathlib import Path

model_dir = Path("models")
model_dir.mkdir(exist_ok=True)

model_path = model_dir / "rf_stationary.joblib"

joblib.dump(rf, model_path)

print(f"Model saved to: {model_path}")