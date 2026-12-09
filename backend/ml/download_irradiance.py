
import requests
import pandas as pd
from pathlib import Path

LATITUDE = 34.927423
LONGITUDE = 33.475382

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "datasets"
OUTPUT_DIR.mkdir(exist_ok=True)

url = "https://re.jrc.ec.europa.eu/api/v5_3/seriescalc"

params = {
    "lat": LATITUDE,
    "lon": LONGITUDE,
    "startyear": 2023,
    "endyear": 2023,
    "pvcalculation": 0,
    "components": 1,
    "raddatabase": "PVGIS-ERA5",
    "outputformat": "json"
}

print("Downloading PVGIS irradiance data...")

response = requests.get(url, params=params, timeout=120)
if response.status_code != 200:
    print("PVGIS error:", response.text)
    response.raise_for_status()

data = response.json()

records = data["outputs"]["hourly"]
df = pd.DataFrame(records)

print("Available columns:", df.columns.tolist())

# PVGIS timestamps are UTC.
df["time"] = pd.to_datetime(
    df["time"],
    format="%Y%m%d:%H%M",
    utc=True
)

# Convert to Cyprus local time.
df["datetime_local"] = (
    df["time"]
    .dt.tz_convert("Europe/Nicosia")
    .dt.tz_localize(None)
)

output_path = OUTPUT_DIR / "pvgis_irradiance_2025.csv"
df.to_csv(output_path, index=False)

print(f"Downloaded {len(df)} hourly records.")
print(f"Saved to: {output_path}")
print(df.head())
