
import requests
import pandas as pd
from pathlib import Path

LATITUDE = 34.927423
LONGITUDE = 33.475382

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "datasets"

url = (
    "https://photovoltaic-geographic-information-system."
    "ec.europa.eu/api/v6/meteorological/series"
)

params = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_time": "2025-03-01 00:00:00",
    "end_time": "2025-12-31 23:00:00",
    "frequency": "Hourly",
    "timezone": "Europe/Nicosia"
}

print("Requesting 2025 irradiance data from PVGIS 6...")

response = requests.get(url, params=params, timeout=180)

if response.status_code != 200:
    print("Status:", response.status_code)
    print("Response:", response.text[:3000])
    response.raise_for_status()

data = response.json()

print("Response keys:", data.keys())

# Save the raw response for inspection
raw_path = OUTPUT_DIR / "pvgis_2025_raw.json"

import json
with open(raw_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Raw response saved:", raw_path)
