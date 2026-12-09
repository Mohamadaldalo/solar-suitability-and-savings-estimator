import requests
import pandas as pd
import time


# ==========================================
# CYPRUS LOCATIONS
# ==========================================

locations = [
    # South Cyprus
    {
        "city": "Nicosia",
        "region": "South",
        "latitude": 35.1856,
        "longitude": 33.3823
    },
    {
        "city": "Limassol",
        "region": "South",
        "latitude": 34.7071,
        "longitude": 33.0226
    },
    {
        "city": "Larnaca",
        "region": "South",
        "latitude": 34.9229,
        "longitude": 33.6233
    },
    {
        "city": "Paphos",
        "region": "South",
        "latitude": 34.7754,
        "longitude": 32.4245
    },
    {
        "city": "Paralimni",
        "region": "South",
        "latitude": 35.0394,
        "longitude": 33.9818
    },

    # North Cyprus
    {
        "city": "Kyrenia",
        "region": "North",
        "latitude": 35.3403,
        "longitude": 33.3199
    },
    {
        "city": "Famagusta",
        "region": "North",
        "latitude": 35.1171,
        "longitude": 33.9433
    },
    {
        "city": "Morphou",
        "region": "North",
        "latitude": 35.1987,
        "longitude": 32.9934
    },
    {
        "city": "Karpaz",
        "region": "North",
        "latitude": 35.5966,
        "longitude": 34.3654
    }
]


# ==========================================
# PVGIS API
# ==========================================

API_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"


all_data = []


for location in locations:

    print(
        f"Downloading data for "
        f"{location['city']} ({location['region']})..."
    )

    params = {
        "lat": location["latitude"],
        "lon": location["longitude"],

        # Solar radiation database
        "raddatabase": "PVGIS-SARAH3",

        # 1 kWp system
        "peakpower": 1,

        # Crystalline silicon
        "pvtechchoice": "crystSi",

        # Free-standing system
        "mountingplace": "free",

        # 35 degree panel angle
        "angle": 35,

        # South-facing
        "aspect": 0,

        # System losses
        "loss": 14,

        # Include terrain horizon
        "usehorizon": 1,

        # Return JSON
        "outputformat": "json"
    }

    try:

        response = requests.get(
            API_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        monthly_data = data["outputs"]["monthly"]["fixed"]

        for month in monthly_data:

            row = {
                "city": location["city"],
                "region": location["region"],
                "latitude": location["latitude"],
                "longitude": location["longitude"],

                "month": month["month"],

                # PV production
                "pv_energy_kwh": month["E_m"],

                # Solar irradiation on panel
                "irradiation_kwh_m2": month["H(i)_m"],

                # Variation / standard deviation
                "irradiation_sd": month["SD_m"]
            }

            all_data.append(row)

        print("  ✓ Success")

    except Exception as e:

        print(
            f"  ✗ Error for "
            f"{location['city']}: {e}"
        )

    # Avoid sending requests too quickly
    time.sleep(1)


# ==========================================
# CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(all_data)


# ==========================================
# SAVE CSV
# ==========================================

df.to_csv(
    "cyprus_solar_data.csv",
    index=False
)


print()
print("=" * 50)
print("DONE!")
print("=" * 50)

print(f"Rows: {len(df)}")
print(f"Locations: {df['city'].nunique()}")

print()
print("File created:")
print("cyprus_solar_data.csv")

print()
print(df.head())