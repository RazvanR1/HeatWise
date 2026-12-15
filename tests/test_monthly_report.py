"""Monthly report: gas against AC, cost, savings, sent on the first of the month."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.heatwise.smart import month_name, monthly_report

from test_integration import BASE, BOILER, _setup, _thermostat

NOV = {"gas_m3": 120.0, "gas_cost": 300.0, "burner_h": 80.0, "ac_kwh": 200.0, "ac_cost": 160.0,
       "ac_gas_cost": 250.0, "hdd": 400.0}
OCT = {"gas_m3": 60.0, "gas_cost": 150.0, "burner_h": 40.0, "ac_kwh": 100.0, "ac_cost": 80.0,
       "ac_gas_cost": 120.0, "hdd": 200.0}


def test_month_name() -> None:
    assert month_name("2026-11", "en") == "November 2026"
    assert month_name("2026-01", "ro") == "ianuarie 2026"
    assert month_name("bad", "en") == "bad"


def test_monthly_report_in_english() -> None:
    text = monthly_report(NOV, OCT, "en", "RON", True, True, False, "2026-11", "2026-10")
    assert "Gas: 120.0 m³ (300.00 RON)" in text
    assert "AC electricity: 200.0 kWh (160.00 RON)" in text
    assert "Total heating: 460.00 RON" in text
    assert "The ACs saved 90.00 RON: the same heat from gas would have cost 250.00 RON" in text
    # 460 / 400 = 1.15 per degree-day, October 230 / 200 = 1.15: the same for the weather
    assert "Cost per degree-day: 1.15 RON, October 2026 1.15 RON (0 %), so about the same" in text
    assert text.endswith("October 2026: 230.00 RON")


def test_monthly_report_in_romanian_with_ac_dearer_than_gas() -> None:
    month = {**NOV, "ac_gas_cost": 100.0, "hdd": 300.0}
    text = monthly_report(month, OCT, "ro", "RON", True, True, False, "2026-11", "2026-10")
    assert "AC-urile au costat cu 60,00 RON mai mult" in text
    assert "deci ai încălzit mai scump" in text
    assert "octombrie 2026: 230,00 RON" in text


def test_monthly_report_first_month_and_empty() -> None:
    text = monthly_report(NOV, None, "en", "RON", True, False, False, "2026-11", None)
    assert "Cost per degree-day: 0.75 RON (400 degree-days)" in text
    assert "ACs" not in text
    assert monthly_report({}, None, "en", "RON", True, True, False, "2026-11", None) == "No heating counted in November 2026."


async def test_report_on_the_first_of_the_month(hass: HomeAssistant, freezer) -> None:
    await hass.config.async_set_time_zone("UTC")
    freezer.move_to("2026-11-30 12:00:00+00:00")
    _thermostat(hass, BOILER, 21, 20.5)
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "notify_targets": ["notify.phone"], "gas_price": 0.3,
               "boiler_power_sensor": "sensor.boiler_power"},
    )
    sent = async_mock_service(hass, "notify", "phone")
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    c._add_period("gas_m3", 100.0)
    c._add_period("gas_cost", 250.0)
    # the month changes
    freezer.move_to("2026-12-01 19:00:00+00:00")
    c._add_period("gas_m3", 1.0)
    assert c.last_month_key == "2026-11"
    assert c.last_month["gas_m3"] == 100.0
    assert c.period_value("gas_m3", "month") == 1.0
    await c._on_report_time(dt_util.utcnow())
    await hass.async_block_till_done()
    titles = [call.data["title"] for call in sent]
    assert "HeatWise: November 2026" in titles
    report = next(call for call in sent if call.data["title"] == "HeatWise: November 2026")
    assert "100.0 m³ (250.00 " in report.data["message"]
    # once per month, even if HeatWise restarts the same day
    before = len(sent)
    await c._on_report_time(dt_util.utcnow() + timedelta(minutes=1))
    await hass.async_block_till_done()
    assert not [call for call in sent[before:] if "November" in call.data["title"]]
    # the button sends it again on request
    await hass.services.async_call(
        "button", "press", {"entity_id": "button.heatwise_home_send_monthly_report"}, blocking=True
    )
    await hass.async_block_till_done()
    assert sent[-1].data["title"] == "HeatWise: November 2026"
