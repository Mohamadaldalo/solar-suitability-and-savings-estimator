
import requests
import pandas as pd
from pathlib import Path

LATITUDE = 34.927423
LONGITUDE = 33.475382
YEAR = 2025

URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"

params = {
    "parameters": "ALLSKY_SFC_SW_DWN",
    "community": "RE",
    "longitude": LONGITUDE,
    "latitude": LATITUDE,
    "start": f"{YEAR}0101",
    "end": f"{YEAR}1231",
    "format": "JSON",
    "time-standard": "LST",
}

print("Requesting hourly solar irradiance data from NASA POWER...")

response = requests.get(URL, params=params, timeout=120)
response.raise_for_status()

data = response.json()

values = data["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]

df = pd.DataFrame(
    values.items(),
    columns=["datetime_local", "ghi_kwh_m2_hour"]
)

df["ghi_kwh_m2_hour"] = pd.to_numeric(
    df["ghi_kwh_m2_hour"], errors="coerce"
)

# NASA POWER uses -999 for missing values
df.loc[df["ghi_kwh_m2_hour"] < 0, "ghi_kwh_m2_hour"] = pd.NA

df["datetime_local"] = pd.to_datetime(
    df["datetime_local"],
    format="%Y%m%d%H"
)

output_path = Path(__file__).resolve().parent / "irradiance_2025.csv"

df.to_csv(output_path, index=False)

print("\nDownload completed.")
print(f"Rows: {len(df)}")
print(f"Missing values: {df['ghi_kwh_m2_hour'].isna().sum()}")
print(f"Saved to: {output_path}")
print("\nFirst five rows:")
print(df.head())
