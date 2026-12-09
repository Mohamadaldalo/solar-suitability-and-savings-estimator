
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "datasets"
FILE = DATA_DIR / "solar_ml_dataset.csv"

df = pd.read_csv(FILE)
df["datetime_local"] = pd.to_datetime(df["datetime_local"])

print("========== DATASET VALIDATION ==========")

print("\n1. Dataset shape:")
print(df.shape)

print("\n2. Date range:")
print("Start:", df["datetime_local"].min())
print("End:", df["datetime_local"].max())

print("\n3. Statistical summary:")
print(df[[
    "pv_power_kw",
    "ghi_kwh_m2_hour",
    "temperature_c",
    "wind_speed_ms"
]].describe())

print("\n4. Nighttime validation:")
night = df[df["ghi_kwh_m2_hour"] == 0]

print("Nighttime records:", len(night))
print("Average PV power at zero irradiance:",
      night["pv_power_kw"].mean())
print("Maximum PV power at zero irradiance:",
      night["pv_power_kw"].max())

print("\n5. Correlation with PV power:")
print(df[[
    "pv_power_kw",
    "ghi_kwh_m2_hour",
    "temperature_c",
    "wind_speed_ms"
]].corr()["pv_power_kw"])

print("\n6. Duplicate timestamps:")
print(df["datetime_local"].duplicated().sum())

print("\nValidation completed.")

