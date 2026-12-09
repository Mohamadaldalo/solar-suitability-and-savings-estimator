
def calculate_annual_consumption(monthly_consumption: float) -> float:
    return monthly_consumption * 12


def calculate_solar_suitability(
    solar_score: float,
    orientation_score: float,
    tilt_score: float,
    roof_area_score: float,
) -> float:
    score = (
        0.50 * solar_score
        + 0.20 * orientation_score
        + 0.15 * tilt_score
        + 0.15 * roof_area_score
    )
    return round(score, 2)


def calculate_pv_capacity(
    annual_consumption: float,
    peak_sun_hours: float,
    performance_ratio: float = 0.80,
) -> float:
    if peak_sun_hours <= 0:
        raise ValueError("Peak sun hours must be greater than zero.")
    if not 0 < performance_ratio <= 1:
        raise ValueError("Performance ratio must be between 0 and 1.")

    return annual_consumption / (peak_sun_hours * performance_ratio)


def calculate_pv_capacity_from_yield(
    annual_consumption: float,
    annual_pv_yield: float,
) -> float:
    if annual_pv_yield <= 0:
        raise ValueError("Annual PV yield must be greater than zero.")
    return annual_consumption / annual_pv_yield


def calculate_number_of_panels(
    pv_capacity_kw: float,
    panel_power_w: float = 400,
) -> int:
    if pv_capacity_kw < 0 or panel_power_w <= 0:
        raise ValueError("Capacity cannot be negative and panel power must be positive.")
    import math
    return math.ceil(pv_capacity_kw * 1000 / panel_power_w)


def calculate_annual_generation(
    pv_capacity_kw: float,
    peak_sun_hours: float,
    performance_ratio: float = 0.80,
) -> float:
    return pv_capacity_kw * peak_sun_hours * performance_ratio


def calculate_annual_savings(
    annual_generation: float,
    electricity_price: float,
) -> float:
    return annual_generation * electricity_price


def calculate_payback_period(
    installation_cost: float,
    annual_savings: float,
) -> float:
    if annual_savings <= 0:
        return float("inf")
    return installation_cost / annual_savings


def calculate_20_year_savings(
    annual_savings: float,
    installation_cost: float,
) -> float:
    return annual_savings * 20 - installation_cost


def calculate_energy_flows(
    annual_generation: float,
    annual_consumption: float,
    self_consumption_ratio: float = 0.40,
) -> dict:
    """Estimate how generated solar energy is used."""
    if annual_generation < 0 or annual_consumption < 0:
        raise ValueError("Energy values cannot be negative.")
    if not 0 <= self_consumption_ratio <= 1:
        raise ValueError("Self-consumption ratio must be between 0 and 1.")

    self_consumed = min(
        annual_generation * self_consumption_ratio,
        annual_consumption,
    )
    exported = annual_generation - self_consumed
    grid_import = annual_consumption - self_consumed

    return {
        "self_consumed_kwh": round(self_consumed, 2),
        "exported_kwh": round(exported, 2),
        "grid_import_kwh": round(grid_import, 2),
    }


def calculate_annual_financials(
    self_consumed_kwh: float,
    exported_kwh: float,
    electricity_price: float,
    export_rate: float = 0.08,
    annual_maintenance: float = 100.0,
) -> dict:
    """Estimate savings, export income, and net annual benefit."""
    if min(
        self_consumed_kwh,
        exported_kwh,
        electricity_price,
        export_rate,
        annual_maintenance,
    ) < 0:
        raise ValueError("Financial inputs cannot be negative.")

    bill_savings = self_consumed_kwh * electricity_price
    export_income = exported_kwh * export_rate
    gross_benefit = bill_savings + export_income
    net_benefit = gross_benefit - annual_maintenance

    return {
        "estimated_bill_savings": round(bill_savings, 2),
        "estimated_export_income": round(export_income, 2),
        "estimated_gross_annual_benefit": round(gross_benefit, 2),
        "estimated_annual_maintenance": round(annual_maintenance, 2),
        "estimated_net_annual_benefit": round(net_benefit, 2),
    }


def calculate_lifetime_net_savings(
    annual_generation: float,
    annual_consumption: float,
    electricity_price: float,
    installation_cost: float,
    self_consumption_ratio: float = 0.40,
    export_rate: float = 0.08,
    annual_maintenance: float = 100.0,
    annual_degradation: float = 0.005,
    years: int = 20,
) -> float:
    """Estimate lifetime savings with declining solar production."""
    if installation_cost < 0:
        raise ValueError("Installation cost cannot be negative.")
    if not 0 <= annual_degradation < 1:
        raise ValueError("Degradation must be between 0 and 1.")
    if years < 1:
        raise ValueError("Years must be at least 1.")

    total_net_benefit = 0.0

    for year in range(years):
        generation = annual_generation * (1 - annual_degradation) ** year

        flows = calculate_energy_flows(
            generation,
            annual_consumption,
            self_consumption_ratio,
        )
        finances = calculate_annual_financials(
            flows["self_consumed_kwh"],
            flows["exported_kwh"],
            electricity_price,
            export_rate,
            annual_maintenance,
        )
        total_net_benefit += finances["estimated_net_annual_benefit"]

    return round(total_net_benefit - installation_cost, 2)
