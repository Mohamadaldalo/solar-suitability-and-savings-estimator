
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "datasets"

pv_file = DATA_DIR / "cyprus_solar_hourly_cleaned.csv"
irradiance_file = DATA_DIR / "irradiance_2025.csv"

print("Loading datasets...")

pv = pd.read_csv(pv_file)
irradiance = pd.read_csv(irradiance_file)

# Convert timestamps to datetime
pv["datetime_local"] = pd.to_datetime(pv["datetime_local"])
irradiance["datetime_local"] = pd.to_datetime(
    irradiance["datetime_local"]
)

# Merge using matching hourly timestamps
merged = pd.merge(
    pv,
    irradiance,
    on="datetime_local",
    how="inner"
)

# Sort chronologically
merged = merged.sort_values("datetime_local").reset_index(drop=True)

# Save result
output_file = DATA_DIR / "solar_ml_dataset.csv"
merged.to_csv(output_file, index=False)

print("\nMerge completed.")
print(f"PV records: {len(pv)}")
print(f"Irradiance records: {len(irradiance)}")
print(f"Matched records: {len(merged)}")
print(f"Columns: {list(merged.columns)}")
print(f"Saved to: {output_file}")

print("\nMissing values:")
print(merged.isna().sum())

print("\nFirst five rows:")
print(merged.head())
