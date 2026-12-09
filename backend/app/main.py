from fastapi import UploadFile, File
from fastapi.responses import Response
from app.image_service import generate_solar_preview
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.calculations import (
    calculate_annual_consumption,
    calculate_pv_capacity_from_yield,
    calculate_number_of_panels,
    calculate_energy_flows,
    calculate_annual_financials,
    calculate_lifetime_net_savings,
    calculate_payback_period,
)
from app.pvgis_service import get_pvgis_data


app = FastAPI(
    title="Solar Energy Estimator",
    description="Solar suitability and savings estimation API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SolarRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    monthly_consumption: float = Field(gt=0)
    electricity_price: float = Field(gt=0)

    installation_cost_per_kw: float = Field(default=1400, gt=0)
    panel_power_w: int = Field(default=400, gt=0)

    # Financial model defaults
    self_consumption_ratio: float = Field(default=0.40, ge=0, le=1)
    export_rate: float = Field(default=0.08, ge=0)
    annual_maintenance: float = Field(default=100, ge=0)
    annual_degradation: float = Field(default=0.005, ge=0, lt=1)


@app.post("/generate-solar-preview")
async def generate_solar_preview_endpoint(
    image: UploadFile = File(...),
):
    allowed_types = {"image/jpeg", "image/png", "image/webp"}

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPG, PNG, or WebP image.",
        )

    image_bytes = await image.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty.",
        )

    if len(image_bytes) > 8 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="The image must be smaller than 8 MB.",
        )

    try:
        generated_image = generate_solar_preview(image_bytes)

        return Response(
            content=generated_image,
            media_type="image/png",
        )

    except Exception as exc:
        print("SOLAR IMAGE GENERATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=502,
            detail=(
                "Image generation failed. The model or inference "
                "provider may be unavailable or require paid access."
            ),
        )

@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/estimate")
def estimate_solar(request: SolarRequest):
    try:
        # Get annual production for a 1 kWp system from PVGIS.
        data = get_pvgis_data(
            latitude=request.latitude,
            longitude=request.longitude,
            peak_power=1.0,
        )

        annual_pv_yield = float(
            data["outputs"]["totals"]["fixed"]["E_y"]
        )

        if annual_pv_yield <= 0:
            raise HTTPException(
                status_code=422,
                detail="PVGIS returned no usable annual production.",
            )

        # Annual household electricity consumption.
        annual_consumption = calculate_annual_consumption(
            request.monthly_consumption
        )

        # Calculate ideal capacity and round up to whole panels.
        calculated_capacity = calculate_pv_capacity_from_yield(
            annual_consumption,
            annual_pv_yield,
        )

        panels = calculate_number_of_panels(
            calculated_capacity,
            request.panel_power_w,
        )

        installed_capacity = (
            panels * request.panel_power_w / 1000
        )

        # Estimated annual production from the installed system.
        annual_generation = installed_capacity * annual_pv_yield

        # Estimate how the solar energy is used.
        energy_flows = calculate_energy_flows(
            annual_generation=annual_generation,
            annual_consumption=annual_consumption,
            self_consumption_ratio=request.self_consumption_ratio,
        )

        # Calculate bill savings, export income and maintenance.
        financials = calculate_annual_financials(
            self_consumed_kwh=energy_flows["self_consumed_kwh"],
            exported_kwh=energy_flows["exported_kwh"],
            electricity_price=request.electricity_price,
            export_rate=request.export_rate,
            annual_maintenance=request.annual_maintenance,
        )

        net_annual_benefit = (
            financials["estimated_net_annual_benefit"]
        )

        # Payback is undefined if annual net benefit is not positive.
        payback = (
            calculate_payback_period(
                installation_cost=(
                    installed_capacity
                    * request.installation_cost_per_kw
                ),
                annual_savings=net_annual_benefit,
            )
            if net_annual_benefit > 0
            else float("inf")
        )

        installation_cost = (
            installed_capacity * request.installation_cost_per_kw
        )

        # Estimate 20-year savings while accounting for degradation.
        twenty_year_savings = calculate_lifetime_net_savings(
            annual_generation=annual_generation,
            annual_consumption=annual_consumption,
            electricity_price=request.electricity_price,
            installation_cost=installation_cost,
            self_consumption_ratio=request.self_consumption_ratio,
            export_rate=request.export_rate,
            annual_maintenance=request.annual_maintenance,
            annual_degradation=request.annual_degradation,
            years=20,
        )

        return {
            "annual_consumption_kwh": round(annual_consumption, 2),
            "annual_pv_yield_per_kw_kwh": round(annual_pv_yield, 2),
            "calculated_capacity_kw": round(calculated_capacity, 2),
            "installed_capacity_kw": round(installed_capacity, 2),
            "number_of_panels": panels,
            "panel_power_w": request.panel_power_w,
            "estimated_annual_generation_kwh": round(
                annual_generation, 2
            ),

            # Energy flow estimates
            "self_consumption_ratio": request.self_consumption_ratio,
            "estimated_self_consumed_kwh": (
                energy_flows["self_consumed_kwh"]
            ),
            "estimated_exported_kwh": energy_flows["exported_kwh"],
            "estimated_grid_import_kwh": (
                energy_flows["grid_import_kwh"]
            ),

            # Financial estimates
            "electricity_price": request.electricity_price,
            "export_rate": request.export_rate,
            "estimated_bill_savings": (
                financials["estimated_bill_savings"]
            ),
            "estimated_export_income": (
                financials["estimated_export_income"]
            ),
            "estimated_annual_savings": (
                financials["estimated_gross_annual_benefit"]
            ),
            "estimated_annual_maintenance": (
                financials["estimated_annual_maintenance"]
            ),
            "estimated_net_annual_benefit": round(
                net_annual_benefit, 2
            ),
            "estimated_installation_cost": round(
                installation_cost, 2
            ),
            "estimated_payback_years": (
                round(payback, 2)
                if payback != float("inf")
                else None
            ),
            "annual_degradation": request.annual_degradation,
            "estimated_20_year_net_savings": round(
                twenty_year_savings, 2
            ),
        }

    except HTTPException:
        raise

    except (KeyError, TypeError, ValueError) as e:
        print("SOLAR ESTIMATION ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail=(
                "Could not interpret the solar data or calculate "
                "the estimate. Check the backend terminal."
            ),
        )

    except Exception as e:
        print("PVGIS ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail=(
                "Could not retrieve solar data from PVGIS. "
                "Please try again."
            ),
        )

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

if STATIC_DIR.exists():
    app.mount(
        "/assets",
        StaticFiles(directory=STATIC_DIR / "assets"),
        name="assets",
    )

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        requested_file = STATIC_DIR / full_path

        if requested_file.is_file():
            return FileResponse(requested_file)

        return FileResponse(STATIC_DIR / "index.html")