"""Optimal stop: learning how fast a room cools down, and stopping before comfort ends."""

import math
from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.heatwise import engine
from custom_components.heatwise.smart import coast_due, cool_rate, predict_cooling

from test_integration import BASE, BOILER, _setup, _thermostat, _tick

NOW = datetime(2026, 12, 15, 21, 0, tzinfo=UTC)


def test_cool_rate_from_one_cool_down() -> None:
    # 21 -> 20 in 2 h at 1 °C outside: k = ln(20 / 19) / 2
    assert cool_rate(None, 21.0, 20.0, 1.0, 2.0) == round(math.log(20 / 19) / 2, 4)
    # smoothed with the previous value
    assert cool_rate(0.05, 21.0, 20.0, 1.0, 2.0) == round(0.7 * 0.05 + 0.3 * math.log(20 / 19) / 2, 4)


def test_cool_rate_rejects_noise() -> None:
    assert cool_rate(None, 21.0, 20.0, 1.0, 0.5) is None  # too short
    assert cool_rate(None, 21.0, 20.9, 1.0, 3.0) is None  # too small a drop
    assert cool_rate(None, 21.0, 20.0, 18.0, 3.0) is None  # too warm outside to tell
    assert cool_rate(None, 21.0, 12.0, 1.0, 1.0) is None  # an open window, not a wall


def test_predict_cooling() -> None:
    assert predict_cooling(21.0, 1.0, 0.0, 5) == 21.0
    assert round(predict_cooling(21.0, 1.0, 0.03, 1.0), 2) == round(1 + 20 * math.exp(-0.03), 2)
    assert predict_cooling(15.0, 20.0, 0.1, 2.0) == 15.0  # warmer outside: no cooling


def test_coast_due() -> None:
    end = NOW + timedelta(minutes=45)
    # loses ~0.45 °C in 45 min at 1 °C outside with k = 0.03
    assert coast_due(end, NOW, 21.0, 21.0, 1.0, 0.03, 60, 0.5)
    assert not coast_due(end, NOW, 21.0, 21.0, 1.0, 0.03, 60, 0.3)
    # too long before the end
    assert not coast_due(NOW + timedelta(minutes=90), NOW, 21.0, 21.0, 1.0, 0.001, 60, 0.5)
    # not learned yet, no outdoor reading, or the room is not warm yet
    assert not coast_due(end, NOW, 21.0, 21.0, 1.0, None, 60, 0.5)
    assert not coast_due(end, NOW, 21.0, 21.0, None, 0.03, 60, 0.5)
    assert not coast_due(end, NOW, 20.5, 21.0, 1.0, 0.001, 60, 0.5)
    assert not coast_due(NOW - timedelta(minutes=1), NOW, 21.0, 21.0, 1.0, 0.03, 60, 0.5)


def test_engine_coast_reason() -> None:
    cfg = engine.ZoneConfig("house", "Home", is_house=True)
    house = engine.HouseState(anyone_home=True)
    st = engine.ZoneState(schedule_on=True, coast=True)
    assert engine.zone_target(cfg, st, house, False, None) == (18.0, "coast")
    # coasting only shortens comfort; it never applies outside it
    st = engine.ZoneState(schedule_on=False, coast=True)
    assert engine.zone_target(cfg, st, house, False, None) == (18.0, "schedule_eco")
    assert engine.explain("coast", "ro").startswith("Rămâne cald")


OPTIONS = {
    **BASE,
    "boiler_entity": BOILER,
    "schedule_entity": "schedule.heat",
    "outdoor_sensor": "sensor.outdoor",
}


async def test_stops_early_when_the_room_stays_warm(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.outdoor", "2", {"unit_of_measurement": "°C"})
    _thermostat(hass, BOILER, 21, 21.1)
    hass.states.async_set(
        "schedule.heat", "on", {"next_event": dt_util.utcnow() + timedelta(minutes=90)}
    )
    # a fast drop would also look like an open window
    entry = await _setup(hass, {**OPTIONS, "window_detect": False})
    controller = entry.runtime_data
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    assert controller.plan.house_reason == "schedule_comfort"
    # nothing learned yet: no early stop even close to the end
    hass.states.async_set(
        "schedule.heat", "on", {"next_event": dt_util.utcnow() + timedelta(minutes=40)}
    )
    await hass.async_block_till_done()
    await _tick(hass)
    assert controller.plan.house_reason == "schedule_comfort"
    controller.cool_rates["house"] = 0.02
    await controller.async_evaluate()
    assert controller.plan.house_reason == "coast"
    assert controller.plan.boiler_target == 18
    attrs = hass.states.get("sensor.heatwise_home_decision").attributes
    assert attrs["stopped_early"] == ["Home"]
    # the room cools faster than expected: heat again until the end of comfort
    _thermostat(hass, BOILER, 18, 20.2)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert controller.plan.house_reason == "schedule_comfort"
    _thermostat(hass, BOILER, 21, 21.0)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert controller.plan.house_reason == "schedule_comfort"


async def test_optimal_stop_can_be_turned_off(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.outdoor", "2", {"unit_of_measurement": "°C"})
    _thermostat(hass, BOILER, 21, 21.1)
    hass.states.async_set(
        "schedule.heat", "on", {"next_event": dt_util.utcnow() + timedelta(minutes=30)}
    )
    entry = await _setup(hass, {**OPTIONS, "optimal_stop": False})
    entry.runtime_data.cool_rates["house"] = 0.01
    async_mock_service(hass, "climate", "set_temperature")
    await entry.runtime_data.async_evaluate()
    assert entry.runtime_data.plan.house_reason == "schedule_comfort"


async def test_learns_how_fast_the_house_cools_down(hass: HomeAssistant, freezer) -> None:
    # noon in the tests' time zone (US/Pacific): no schedule step or new day in the 2 hours, whenever CI runs
    freezer.move_to("2026-12-15 12:00:00-08:00")
    hass.states.async_set("sensor.outdoor", "1", {"unit_of_measurement": "°C"})
    _thermostat(hass, BOILER, 18, 21.0)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "outdoor_sensor": "sensor.outdoor"})
    controller = entry.runtime_data
    controller.set_control(False)
    await _tick(hass)
    assert "house" in controller._cool_sessions
    # the radiators still give heat for a while: the cool-down starts at the peak
    _thermostat(hass, BOILER, 18, 21.2)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert controller._cool_sessions["house"][1] == 21.2
    freezer.tick(timedelta(hours=2))
    _thermostat(hass, BOILER, 18, 20.2)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    # the heating comes back on: the cool-down ends with the last idle reading
    _thermostat(hass, BOILER, 21, 20.2)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert "house" not in controller._cool_sessions
    k = controller.cool_rates["house"]
    assert 0.02 < k < 0.03
    assert controller.cool_rate("kitchen") == k
