"""Fixes from the 1.8 code review: room warm-ups, reports after a restart, one evaluation at a time."""

import asyncio
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.heatwise.const import DOMAIN

TRV = "climate.kitchen_trv"
BASE = {"comfort_temp": 21, "eco_temp": 18, "away_temp": 16, "frost_temp": 7}
ROOM = {"zone_id": "k1", "zone_name": "Kitchen", "trvs": [TRV], "temp_sensor": "sensor.kitchen",
        "trv_follow_boiler": False}


def _trv(hass, temp, current):
    hass.states.async_set(TRV, "heat", {
        "temperature": temp, "current_temperature": current, "min_temp": 5, "max_temp": 30,
        "target_temp_step": 0.5, "hvac_modes": ["off", "heat"],
    })


def _room(hass, value):
    hass.states.async_set("sensor.kitchen", str(value), {"unit_of_measurement": "°C", "device_class": "temperature"})


async def _setup(hass: HomeAssistant, options: dict, stored: dict | None = None, storage=None) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Home", data={"name": "Home"}, options=options)
    if stored is not None:
        storage[f"heatwise.{entry.entry_id}"] = {"version": 1, "key": f"heatwise.{entry.entry_id}", "data": stored}
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _tick(hass: HomeAssistant, seconds: int = 10) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await hass.async_block_till_done()


async def test_valve_room_learns_its_warm_up(hass: HomeAssistant, freezer) -> None:
    """The valve gets more than the room's target (its boost): the warm-up still ends at the target."""
    freezer.move_to("2026-12-15 14:00:00+02:00")
    async_mock_service(hass, "climate", "set_temperature")
    _room(hass, 19.0)
    _trv(hass, 22.0, 19.0)  # target 21 + the boost that opens the valve
    entry = await _setup(hass, {**BASE, "zones": [ROOM]})
    c = entry.runtime_data
    for _ in range(3):  # the first warm-up is measured against the device until there is a plan
        await _tick(hass, 60)
    assert c.plan.zones["k1"].trv_target == 22.0
    assert "k1" in c._heat_sessions
    freezer.tick(timedelta(hours=1))
    _room(hass, 21.0)
    _trv(hass, 22.0, 21.0)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert "k1" not in c._heat_sessions
    assert 1.8 <= c.heat_rates["k1"] <= 2.2
    assert c.models["k1"].warmups == 1


async def test_month_that_ended_during_a_restart_is_kept(hass: HomeAssistant, freezer, hass_storage) -> None:
    freezer.move_to("2026-12-01 12:00:00+00:00")  # early morning in the test time zone
    values = {"gas_m3": 40.0, "gas_cost": 120.0, "hdd": 300.0}
    stored = {
        "periods": {
            "keys": {"today": "2026-11-30", "week": "2026-W48", "month": "2026-11", "year": "2026"},
            "values": {"today": values, "week": values, "month": values, "year": values},
            "last_month": {"gas_m3": 30.0}, "last_month_key": "2026-10",
        },
        "periods_version": 2,
    }
    entry = await _setup(hass, BASE, stored, hass_storage)
    c = entry.runtime_data
    assert c.last_month_key == "2026-11"
    assert c.last_month["gas_m3"] == 40.0
    assert c.prev_month_key == "2026-10"
    assert c.prev_month == {"gas_m3": 30.0}
    assert c.last_week["gas_m3"] == 40.0  # Monday 1 December: week 48 ended overnight
    assert c.period_value("gas_m3", "month") == 0.0
    assert c.period_value("gas_m3", "year") == 40.0


async def test_restart_within_the_month_changes_nothing(hass: HomeAssistant, freezer, hass_storage) -> None:
    freezer.move_to("2026-12-10 12:00:00+02:00")
    values = {"gas_m3": 5.0}
    stored = {
        "periods": {
            "keys": {"today": "2026-12-10", "week": "2026-W50", "month": "2026-12", "year": "2026"},
            "values": {"today": values, "week": values, "month": values, "year": values},
            "last_month": {"gas_m3": 40.0}, "last_month_key": "2026-11",
        },
        "periods_version": 2,
    }
    entry = await _setup(hass, BASE, stored, hass_storage)
    c = entry.runtime_data
    assert c.last_month_key == "2026-11" and c.last_month == {"gas_m3": 40.0}
    assert c.prev_month is None
    assert c.period_value("gas_m3", "month") == 5.0


async def test_one_evaluation_at_a_time(hass: HomeAssistant) -> None:
    entry = await _setup(hass, BASE)
    c = entry.runtime_data
    runs = 0
    gate = asyncio.Event()

    async def slow() -> None:
        nonlocal runs
        runs += 1
        await gate.wait()

    c._async_evaluate = slow
    first = hass.async_create_task(c.async_evaluate())
    await asyncio.sleep(0)
    await c.async_evaluate()  # while the first one waits on a device
    assert runs == 1
    gate.set()
    await first
    assert c._debounce_unsub is not None  # the second one runs again shortly
