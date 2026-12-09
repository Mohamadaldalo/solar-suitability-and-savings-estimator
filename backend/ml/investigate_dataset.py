
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "datasets"
df = pd.read_csv(DATA_DIR / "solar_ml_dataset.csv")

print("=== IRRADIANCE VALUES ===")
print(df["ghi_kwh_m2_hour"].describe())

print("\n=== HIGHEST IRRADIANCE RECORDS ===")
print(
    df.nlargest(10, "ghi_kwh_m2_hour")[
        ["datetime_local", "ghi_kwh_m2_hour", "pv_power_kw"]
    ].to_string(index=False)
)

print("\n=== PV POWER AT ZERO IRRADIANCE ===")
night = df[df["ghi_kwh_m2_hour"] == 0]

print(
    night.nlargest(10, "pv_power_kw")[
        ["datetime_local", "ghi_kwh_m2_hour", "pv_power_kw"]
    ].to_string(index=False)
)

print("\n=== DAYTIME PV POWER ===")
day = df[df["ghi_kwh_m2_hour"] > 0]

print("Daytime records:", len(day))
print("Average daytime PV power:", day["pv_power_kw"].mean())
print("Maximum daytime PV power:", day["pv_power_kw"].max())
