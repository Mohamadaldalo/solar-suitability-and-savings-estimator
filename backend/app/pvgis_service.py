import requests


PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"


def get_pvgis_data(
    latitude: float,
    longitude: float,
    peak_power: float = 1.0,
    loss: float = 14.0,
) -> dict:

    params = {
        "lat": latitude,
        "lon": longitude,
        "peakpower": peak_power,
        "loss": loss,
        "optimalinclination": 1,
        "optimalangles": 1,
        "outputformat": "json",
    }

    response = requests.get(
        PVGIS_URL,
        params=params,
        timeout=30,
    )

    print("Request URL:", response.url)
    print("Status:", response.status_code)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":
    data = get_pvgis_data(
        latitude=35.1856,
        longitude=33.3823,
    )

    annual_energy = data["outputs"]["totals"]["fixed"]["E_y"]

    print("Annual PV production:", annual_energy, "kWh/year")