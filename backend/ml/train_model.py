
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "datasets" / "cyprus_solar_hourly_cleaned.csv"
MODEL_PATH = BASE_DIR / "solar_power_model.pkl"

# Load dataset
df = pd.read_csv(DATA_PATH)

# Prepare features
df["wind_direction_sin"] = np.sin(
    np.radians(df["wind_direction_deg"])
)
df["wind_direction_cos"] = np.cos(
    np.radians(df["wind_direction_deg"])
)

features = [
    "temperature_c",
    "wind_speed_ms",
    "wind_direction_sin",
    "wind_direction_cos",
    "hour",
    "month",
    "day_of_year",
    "day_of_week",
]

target = "pv_power_kw"

df = df.dropna(subset=features + [target])
df = df.sort_values("datetime_local")

X = df[features]
y = df[target]

# Chronological train/test split
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# Train model
model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("Model Evaluation")
print("----------------")
print(f"MAE:  {mae:.4f} kW")
print(f"RMSE: {rmse:.4f} kW")
print(f"R2:   {r2:.4f}")

# Save model
joblib.dump(
    {"model": model, "features": features},
    MODEL_PATH
)

print(f"\nModel saved to: {MODEL_PATH}")
