"""Electric heaters: energy and cost, and no weekly valve exercise."""

from datetime import datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service
from test_integration import BASE, TRV, _setup, _thermostat, _tick

from custom_components.heatwise.smart import monthly_report, weekly_report

POWER = {"unit_of_measurement": "W", "device_class": "power"}
HEATER = "climate.office_heater"
MONDAY_10 = datetime(2026, 12, 14, 10, 1)


def _heater(hass: HomeAssistant, temp: float, current: float, action: str | None = None) -> None:
    _thermostat(hass, HEATER, temp, current)
    if action is not None:
        state = hass.states.get(HEATER)
        hass.states.async_set(HEATER, state.state, {**state.attributes, "hvac_action": action})


def _zone(**extra):
    return {"zone_id": "o", "zone_name": "Office", "trvs": [HEATER], **extra}


async def _monday(hass: HomeAssistant, freezer) -> None:
    freezer.move_to(dt_util.as_utc(MONDAY_10.replace(tzinfo=dt_util.get_default_time_zone())))


async def test_generic_thermostat_is_not_exercised(hass: HomeAssistant, freezer) -> None:
    await _monday(hass, freezer)
    er.async_get(hass).async_get_or_create("climate", "generic_thermostat", "office", suggested_object_id="office_heater")
    _heater(hass, 21, 21.0)
    _thermostat(hass, TRV, 21, 21.0)
    entry = await _setup(
        hass,
        {**BASE, "zones": [_zone(), {"zone_id": "k", "zone_name": "Kitchen", "trvs": [TRV]}]},
    )
    calls = async_mock_service(hass, "climate", "set_temperature")
    controller = entry.runtime_data
    await controller.async_evaluate()
    assert controller.is_electric(controller.zones[0])
    assert not controller.is_electric(controller.zones[1])
    # the real valve opens fully, the heater keeps its normal setpoint
    sent = {c.data["entity_id"]: c.data["temperature"] for c in calls}
    assert controller.exercise_until is not None
    assert sent[TRV] == 30
    assert sent.get(HEATER, 21) == 21


async def test_no_exercise_at_all_with_only_electric_heaters(hass: HomeAssistant, freezer) -> None:
    await _monday(hass, freezer)
    _heater(hass, 21, 21.0)
    entry = await _setup(hass, {**BASE, "zones": [_zone(electric_heaters=True)]})
    async_mock_service(hass, "climate", "set_temperature")
    await entry.runtime_data.async_evaluate()
    assert entry.runtime_data.exercise_until is None


async def test_heater_plugs_are_counted(hass: HomeAssistant, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Bucharest")
    freezer.move_to("2026-12-15 12:00:00+02:00")
    _heater(hass, 21, 19.0)
    hass.states.async_set("sensor.heater_plug", "0", POWER)
    entry = await _setup(
        hass,
        {**BASE, "control": False, "electricity_price": 1.2,
         "zones": [_zone(heater_power_sensors=["sensor.heater_plug"])]},
    )
    await _tick(hass, 70)
    # an hour at 2 kW: 2 kWh, 2.40
    hass.states.async_set("sensor.heater_plug", "2000", POWER)
    await hass.async_block_till_done()
    for _ in range(4):
        freezer.tick(timedelta(minutes=15))
        hass.states.async_set("sensor.heater_plug", "2000.5", POWER)
        await hass.async_block_till_done()
        hass.states.async_set("sensor.heater_plug", "2000", POWER)
        await hass.async_block_till_done()
    hass.states.async_set("sensor.heater_plug", "0", POWER)
    await hass.async_block_till_done()
    await _tick(hass, 70)

    def val(eid):
        return float(hass.states.get(eid).state)

    c = entry.runtime_data
    assert c.has_electric_heaters and c.has_heater_power
    assert abs(c.period_value("heater_kwh", "today") - 2.0) < 0.01
    assert abs(val("sensor.heatwise_home_electric_heater_energy_today") - 2.0) < 0.01
    assert abs(val("sensor.heatwise_home_electric_heater_cost_this_month") - 2.4) < 0.01
    assert abs(val("sensor.heatwise_home_electric_heater_energy_total") - 2.0) < 0.01
    assert abs(val("sensor.heatwise_home_heating_cost_today") - 2.4) < 0.01
    assert abs(val("sensor.heatwise_home_heating_cost_total") - 2.4) < 0.01
    assert float(hass.states.get("sensor.heatwise_home_electricity_price").state) == 1.2


async def test_rated_power_while_the_thermostat_heats(hass: HomeAssistant, freezer) -> None:
    freezer.move_to("2026-12-15 12:00:00+02:00")
    _heater(hass, 21, 19.0, action="heating")
    second = "climate.office_heater_2"
    _thermostat(hass, second, 21, 19.0)
    state = hass.states.get(second)
    hass.states.async_set(second, state.state, {**state.attributes, "hvac_action": "idle"})
    entry = await _setup(
        hass,
        {**BASE, "control": False, "electricity_price": 1.0,
         "zones": [_zone(trvs=[HEATER, second], heater_watts=1500)]},
    )
    await _tick(hass, 70)
    for _ in range(30):  # 30 minutes: one heater heats, the other idles
        freezer.tick(timedelta(minutes=1))
        await _tick(hass, 0)
    # the first heater stops: nothing more counted
    _heater(hass, 21, 21.2, action="idle")
    await hass.async_block_till_done()
    for _ in range(10):
        freezer.tick(timedelta(minutes=1))
        await _tick(hass, 0)
    c = entry.runtime_data
    assert abs(c.period_value("heater_kwh", "today") - 0.75) < 0.05
    assert abs(c.heating_cost("today") - 0.75) < 0.05


def test_reports_have_a_heater_line() -> None:
    week = {"heater_kwh": 120.0, "heater_cost": 144.0}
    text = weekly_report(week, {"heater_cost": 100.0}, "en", "RON", False, False, has_heaters=True)
    assert "Electric heaters: 120.0 kWh (144.00 RON)" in text
    assert "144.00" in text.split("\n")[1]  # the total
    ro = weekly_report(week, None, "ro", "RON", False, False, has_heaters=True)
    assert ro.startswith("Calorifere electrice:")
    month = monthly_report(week, None, "en", "RON", False, False, False, "2026-11", None, has_heaters=True)
    assert "Electric heaters" in month
    assert monthly_report({}, None, "en", "RON", False, False, False, "2026-11", None, has_heaters=True) == (
        "No heating counted in November 2026."
    )
