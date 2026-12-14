"""Nearby presence (eco instead of away) and schedules for weekends and holidays."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service
from test_integration import BASE, BOILER, TRV, _setup, _thermostat, _tick

from custom_components.heatwise import engine

DIST = "sensor.home_a_distance"


def test_engine_nearby_is_eco() -> None:
    cfg = engine.ZoneConfig("house", "Home", is_house=True)
    st = engine.ZoneState(schedule_on=True)
    house = engine.HouseState(anyone_home=False, nearby=True, long_away_temp=14.0)
    assert engine.zone_target(cfg, st, house, False, None) == (18.0, "nearby")
    house.arriving = True
    assert engine.zone_target(cfg, st, house, False, None) == (21.0, "arriving")
    house = engine.HouseState(anyone_home=True, nearby=True)
    assert engine.zone_target(cfg, st, house, False, None) == (21.0, "schedule_comfort")
    assert engine.explain("nearby", "ro").startswith("Nu e nimeni acasă")


async def test_nearby_keeps_eco_while_away(hass: HomeAssistant) -> None:
    hass.states.async_set("person.a", "not_home")
    hass.states.async_set(DIST, "3000", {"unit_of_measurement": "m"})
    _thermostat(hass, BOILER, 16, 19.0)
    entry = await _setup(
        hass,
        {**BASE, "boiler_entity": BOILER, "persons": ["person.a"], "arrival_sensors": [DIST], "nearby_km": 5},
    )
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    plan = entry.runtime_data.plan
    assert plan.house_reason == "nearby"
    assert plan.boiler_target == 18
    assert hass.states.get("sensor.heatwise_home_decision").attributes["nearby"] is True
    hass.states.async_set(DIST, "40000", {"unit_of_measurement": "m"})
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.house_reason == "away"


async def test_nearby_is_off_by_default(hass: HomeAssistant) -> None:
    hass.states.async_set("person.a", "not_home")
    hass.states.async_set(DIST, "1", {"unit_of_measurement": "km"})
    entry = await _setup(hass, {**BASE, "persons": ["person.a"], "arrival_sensors": [DIST]})
    await _tick(hass)
    assert entry.runtime_data.plan.house_reason == "away"


async def test_day_off_schedule_on_weekends_and_holidays(hass: HomeAssistant) -> None:
    later = dt_util.utcnow() + timedelta(hours=5)
    hass.states.async_set("schedule.work", "off", {"next_event": later})
    hass.states.async_set("schedule.home", "on", {"next_event": later})
    hass.states.async_set("binary_sensor.workday", "on")
    entry = await _setup(
        hass,
        {
            **BASE,
            "schedule_entity": "schedule.work",
            "schedule_offday": "schedule.home",
            "workday_sensor": "binary_sensor.workday",
        },
    )
    controller = entry.runtime_data
    await _tick(hass)
    assert controller.plan.house_reason == "schedule_eco"
    hass.states.async_set("binary_sensor.workday", "off")
    await hass.async_block_till_done()
    await _tick(hass)
    assert controller.house_schedule() == "schedule.home"
    assert controller.plan.house_reason == "schedule_comfort"
    attrs = hass.states.get("sensor.heatwise_home_decision").attributes
    assert attrs["schedule_in_use"] == "schedule.home"


async def test_zone_day_off_schedule(hass: HomeAssistant) -> None:
    later = dt_util.utcnow() + timedelta(hours=5)
    hass.states.async_set("schedule.house", "on", {"next_event": later})
    hass.states.async_set("schedule.room_off", "off", {"next_event": later})
    hass.states.async_set("binary_sensor.workday", "off")
    _thermostat(hass, TRV, 21, 21.0)
    zone = {"zone_id": "k", "zone_name": "Kitchen", "trvs": [TRV], "schedule_offday": "schedule.room_off"}
    entry = await _setup(
        hass,
        {**BASE, "schedule_entity": "schedule.house", "workday_sensor": "binary_sensor.workday", "zones": [zone]},
    )
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    plan = entry.runtime_data.plan
    assert plan.house_reason == "schedule_comfort"
    assert plan.zones["k"].reason == "schedule_eco"
    # on a working day the room has no schedule of its own: it follows the house
    hass.states.async_set("binary_sensor.workday", "on")
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.zones["k"].reason == "schedule_comfort"
