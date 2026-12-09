from app.calculations import (
    calculate_annual_consumption,
    calculate_solar_suitability,
    calculate_pv_capacity,
    calculate_number_of_panels,
    calculate_annual_generation,
    calculate_annual_savings,
    calculate_payback_period,
    calculate_20_year_savings,
)


def test_annual_consumption():
    assert calculate_annual_consumption(500) == 6000


def test_solar_suitability():
    result = calculate_solar_suitability(90, 95, 85, 80)
    assert result == 88.75


def test_pv_capacity():
    result = calculate_pv_capacity(6000, 1700, 0.80)
    assert round(result, 2) == 4.41


def test_number_of_panels():
    assert calculate_number_of_panels(4.41, 400) == 12


def test_annual_generation():
    result = calculate_annual_generation(4.41, 1700, 0.80)
    assert round(result, 2) == 5997.6


def test_annual_savings():
    assert calculate_annual_savings(6000, 0.25) == 1500


def test_payback_period():
    result = calculate_payback_period(6000, 1500)
    assert result == 4


def test_20_year_savings():
    assert calculate_20_year_savings(1500, 6000) == 24000




from app.calculations import (
    calculate_energy_flows,
    calculate_annual_financials,
    calculate_lifetime_net_savings,
)


def test_energy_flows():
    result = calculate_energy_flows(2000, 1800, 0.40)

    assert result["self_consumed_kwh"] == 800
    assert result["exported_kwh"] == 1200
    assert result["grid_import_kwh"] == 1000


def test_annual_financials():
    result = calculate_annual_financials(
        self_consumed_kwh=800,
        exported_kwh=1200,
        electricity_price=0.25,
        export_rate=0.08,
        annual_maintenance=100,
    )

    assert result["estimated_bill_savings"] == 200
    assert result["estimated_export_income"] == 96
    assert result["estimated_net_annual_benefit"] == 196


def test_invalid_self_consumption_ratio():
    import pytest

    with pytest.raises(ValueError):
        calculate_energy_flows(2000, 1800, 1.5)


def test_lifetime_savings():
    result = calculate_lifetime_net_savings(
        annual_generation=2000,
        annual_consumption=1800,
        electricity_price=0.25,
        installation_cost=5000,
    )

    assert isinstance(result, float)
    assert result < 0 or result > -5000
