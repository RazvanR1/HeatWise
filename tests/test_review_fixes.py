"""Private data in diagnostics, Fahrenheit homes and taking the thermostat back."""

import json

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util.unit_system import US_CUSTOMARY_SYSTEM
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.heatwise.const import DOMAIN
from custom_components.heatwise.diagnostics import async_get_config_entry_diagnostics

BOILER = "climate.boiler"
TRV = "climate.kitchen_trv"
BASE = {"comfort_temp": 21, "eco_temp": 18, "away_temp": 16, "frost_temp": 7}


def _thermostat(hass, entity_id, temp, current, presets=None, preset=None, fahrenheit=False):
    attrs = {
        "temperature": temp,
        "current_temperature": current,
        "min_temp": 41 if fahrenheit else 5,
        "max_temp": 86 if fahrenheit else 30,
        "target_temp_step": 1 if fahrenheit else 0.5,
        "hvac_modes": ["off", "heat"],
    }
    if presets is not None:
        attrs["preset_modes"] = presets
        attrs["preset_mode"] = preset
    hass.states.async_set(entity_id, "heat", attrs)


async def _setup(hass: HomeAssistant, options: dict) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Home", data={"name": "Home"}, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.fixture
def fahrenheit(hass: HomeAssistant):
    hass.config.units = US_CUSTOMARY_SYSTEM
    return hass


# ------------------------------------------------------------------ diagnostics
async def test_diagnostics_leave_out_people(hass: HomeAssistant) -> None:
    hass.states.async_set("person.dana", "home")
    _thermostat(hass, BOILER, 21, 20.0)
    entry = await _setup(
        hass,
        {
            **BASE,
            "boiler_entity": BOILER,
            "persons": ["person.dana"],
            "notify_targets": ["notify.mobile_app_dana_phone"],
            "notify_window_targets": ["notify.mobile_app_alex_phone"],
            "arrival_sensors": ["sensor.dana_phone_distance"],
            "zones": [{"zone_id": "r1", "zone_name": "Room", "trvs": ["climate.room_trv"],
                       "persons": ["person.dana"], "arrival_sensors": ["sensor.dana_phone_distance"]}],
        },
    )
    await entry.runtime_data.async_evaluate()
    entry.runtime_data.arrival.who = "Dana"
    data = await async_get_config_entry_diagnostics(hass, entry)
    text = json.dumps(data, default=str)
    for private in ("person.dana", "mobile_app_dana", "mobile_app_alex", "dana_phone_distance", "Dana"):
        assert private not in text, private
    assert data["config"]["persons"] == "**REDACTED**"
    assert data["config"]["name"] == "**REDACTED**"
    assert data["state"]["arrival"]["who"] == "**REDACTED**"
    # the rest is still there to debug with
    assert data["config"]["comfort_temp"] == 21
    assert data["state"]["plan"] is not None


# ------------------------------------------------------------------ Fahrenheit
async def test_fahrenheit_setpoints_go_out_in_fahrenheit(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    _thermostat(hass, BOILER, 60, 66.2, fahrenheit=True)  # room at 19 °C
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER})
    temps = async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert c.room_temperature("house") == pytest.approx(19.0)
    assert c.plan.boiler_target == 21  # HeatWise thinks in °C
    sent = [t.data["temperature"] for t in temps if t.data["entity_id"] == BOILER]
    assert sent[-1] == 70  # 21 °C = 69.8 °F, on the thermostat's 1 °F step
    # its own thermostat shows °F
    house = hass.states.get("climate.heatwise_home")
    assert house.attributes["temperature"] == 70  # shown in whole °F
    assert house.attributes["min_temp"] == 41 and house.attributes["max_temp"] == 86
    assert house.attributes["target_temp_step"] == 1  # whole °F for the panel's + and -


async def test_fahrenheit_readings_come_in_as_celsius(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    _thermostat(hass, BOILER, 70, 68, fahrenheit=True)
    hass.states.async_set("sensor.outdoor", "50", {"unit_of_measurement": "°F"})
    hass.states.async_set("sensor.room", "20", {"unit_of_measurement": "°C"})
    hass.states.async_set("weather.home", "sunny", {"temperature": 41, "temperature_unit": "°F"})
    async_mock_service(hass, "climate", "set_temperature")
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "outdoor_sensor": "sensor.outdoor",
                   "house_temp_sensor": "sensor.room"}
    )
    c = entry.runtime_data
    assert c._outdoor() == pytest.approx(10.0)
    assert c.room_temperature("house") == pytest.approx(20.0)  # a sensor that reports °C stays as it is
    assert c._temp(hass.states.get("weather.home"), "temperature") == pytest.approx(5.0)


async def test_fahrenheit_manual_change_is_kept_in_celsius(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    _thermostat(hass, BOILER, 70, 68, fahrenheit=True)
    async_mock_service(hass, "climate", "set_temperature")
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER})
    c = entry.runtime_data
    c._last_sent.clear()
    c._detect_manual("house", BOILER, hass.states.get(BOILER), None)  # nothing to compare: ignored
    old = hass.states.get(BOILER)
    _thermostat(hass, BOILER, 72, 68, fahrenheit=True)
    c._detect_manual("house", BOILER, old, hass.states.get(BOILER))
    assert c.overrides["house"][0] == pytest.approx(22.22, abs=0.01)


async def test_fahrenheit_fallback_temperature(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    _thermostat(hass, BOILER, 70, 68, fahrenheit=True)
    entry = await _setup(
        hass,
        {**BASE, "boiler_entity": BOILER, "fallback_mode": "temperature", "fallback_temp": 15,
         "fallback_on_shutdown": True},
    )
    temps = async_mock_service(hass, "climate", "set_temperature")
    await entry.runtime_data._on_stop(None)
    assert temps[-1].data["temperature"] == 59


async def test_fahrenheit_forms_show_and_take_fahrenheit(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    _thermostat(hass, BOILER, 70, 68, fahrenheit=True)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "window_drop": 0.8})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "house"})
    assert result["type"] is FlowResultType.FORM
    fields = {str(k): k for k in result["data_schema"].schema}
    assert fields["comfort_temp"].default() == pytest.approx(69.8)
    assert fields["window_drop"].default() == pytest.approx(1.4)
    comfort = result["data_schema"].schema[fields["comfort_temp"]]
    assert comfort.config["min"] == 41 and comfort.config["max"] == 86
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"boiler_entity": BOILER, "comfort_temp": 70, "eco_temp": 64.4, "away_temp": 60.8, "frost_temp": 44.6,
         "window_drop": 1.8},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()  # the house reloads with the new options
    assert entry.options["comfort_temp"] == pytest.approx(21.11)
    assert entry.options["eco_temp"] == pytest.approx(18.0)
    assert entry.options["window_drop"] == pytest.approx(1.0)


async def test_fahrenheit_new_house_defaults(fahrenheit: HomeAssistant) -> None:
    hass = fahrenheit
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    fields = {str(k): k for k in result["data_schema"].schema}
    assert fields["comfort_temp"].default() == 70
    assert fields["frost_temp"].default() == 45
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Home"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["comfort_temp"] == pytest.approx(21.11)
    assert result["data"]["frost_temp"] == pytest.approx(7.22)


async def test_celsius_forms_are_unchanged(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 21, 20)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "house"})
    fields = {str(k): k for k in result["data_schema"].schema}
    assert fields["comfort_temp"].default() == 21
    house = hass.states.get("climate.heatwise_home").attributes
    assert house["target_temp_step"] == 0.5
    assert house["min_temp"] == 5 and house["max_temp"] == 30
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"boiler_entity": BOILER, "comfort_temp": 20.5}
    )
    await hass.async_block_till_done()
    assert entry.options["comfort_temp"] == 20.5


# ------------------------------------------------------- taking the thermostat back
async def test_restore_never_picks_a_preset_nobody_chose(hass: HomeAssistant) -> None:
    """In the fallback preset with no remembered preset and no manual: leave it, tell the user once."""
    _thermostat(hass, BOILER, 21, 20.0, presets=["away", "boost", "program"], preset="program")
    sent = async_mock_service(hass, "notify", "phone")
    entry = await _setup(
        hass,
        {**BASE, "boiler_entity": BOILER, "fallback_mode": "preset", "fallback_preset": "program",
         "notify_targets": ["notify.phone"]},
    )
    presets = async_mock_service(hass, "climate", "set_preset_mode")
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    await c.async_evaluate()
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert not presets
    told = [m for m in sent if m.data["title"] == "HeatWise: thermostat preset"]
    assert len(told) == 1
    assert "program" in told[0].data["message"]


async def test_restore_skips_a_remembered_preset_that_is_gone(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 21, 20.0, presets=["comfort", "away", "program"], preset="comfort")
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "fallback_mode": "preset", "fallback_preset": "program"}
    )
    presets = async_mock_service(hass, "climate", "set_preset_mode")
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    c.set_control(False)
    await hass.async_block_till_done()
    assert c._fallback_preset_before == "comfort"
    # the thermostat no longer offers "comfort"
    _thermostat(hass, BOILER, 21, 20.0, presets=["away", "boost", "program"], preset="program")
    presets.clear()
    c.set_control(True)
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert not presets


async def test_restore_remembered_preset(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 21, 20.0, presets=["comfort", "away", "program"], preset="comfort")
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "fallback_mode": "preset", "fallback_preset": "program"}
    )
    presets = async_mock_service(hass, "climate", "set_preset_mode")
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    c.set_control(False)
    await hass.async_block_till_done()
    _thermostat(hass, BOILER, 21, 20.0, presets=["comfort", "away", "program"], preset="program")
    c.set_control(True)
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert presets[-1].data["preset_mode"] == "comfort"


async def test_fahrenheit_forecast_comes_in_as_celsius(fahrenheit: HomeAssistant) -> None:
    from datetime import timedelta

    from homeassistant.core import SupportsResponse
    from homeassistant.util import dt as dt_util

    hass = fahrenheit
    start = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    items = [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": t} for i, t in enumerate([32, 23])]
    hass.states.async_set("weather.home", "cloudy", {"temperature": 32, "temperature_unit": "°F"})
    async_mock_service(
        hass, "weather", "get_forecasts",
        response={"weather.home": {"forecast": items}}, supports_response=SupportsResponse.ONLY,
    )
    _thermostat(hass, BOILER, 70, 68, fahrenheit=True)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "weather_entity": "weather.home"})
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    await c.async_evaluate()
    assert [round(t, 1) for _, t in c.forecast] == [0.0, -5.0]
