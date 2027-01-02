"""Device care: valve calibration, commands that did not arrive, valve exercise, batteries."""

from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service
from test_integration import BASE, BOILER, TRV, _setup, _thermostat

from custom_components.heatwise.devices import (
    Delivery,
    SentCommand,
    battery_low,
    delivery_failed,
    exercise_due,
    is_own_echo,
    track_delivery,
    trv_offset,
)

NOW = datetime(2026, 12, 14, 10, 2, tzinfo=UTC)  # a Monday


def test_trv_offset_follows_slowly_and_is_capped() -> None:
    assert trv_offset(None, 23.0, 21.0) == 2.0
    assert trv_offset(2.0, 21.0, 21.0) == 1.8
    assert trv_offset(None, 30.0, 20.0) == 3.0
    assert trv_offset(None, 18.0, 22.0) == -3.0
    assert trv_offset(1.0, None, 21.0) == 1.0
    assert trv_offset(None, 21.0, None) is None


def test_delivery_is_reported_once_when_it_keeps_failing() -> None:
    pending = None
    for minute in range(5):
        pending = track_delivery(pending, 21.0, 18.0, 0.5, NOW + timedelta(minutes=minute))
    assert pending.attempts == 5
    assert not delivery_failed(pending, 5, 5, NOW + timedelta(minutes=4))
    assert delivery_failed(pending, 5, 5, NOW + timedelta(minutes=5))
    pending.notified = True
    assert not delivery_failed(pending, 5, 5, NOW + timedelta(minutes=6))
    # shown: done; a new value starts over
    assert track_delivery(pending, 21.0, 21.0, 0.5, NOW) is None
    fresh = track_delivery(Delivery(21.0, NOW, 9), 19.0, 18.0, 0.5, NOW)
    assert fresh.attempts == 1 and fresh.value == 19.0


def test_exercise_due_once_on_monday_morning() -> None:
    assert exercise_due(NOW, None)
    assert not exercise_due(NOW, "2026-12-14")
    assert not exercise_due(NOW + timedelta(hours=1), None)
    assert not exercise_due(NOW + timedelta(days=1), None)
    assert not exercise_due(NOW + timedelta(minutes=5), None)


def test_battery_low_with_hysteresis() -> None:
    assert battery_low("15", False) is True
    assert battery_low("25", True) is True
    assert battery_low("25", False) is False
    assert battery_low("35", True) is False
    assert battery_low("on", False) is True
    assert battery_low("off", True) is False
    assert battery_low("unavailable", True) is None
    assert battery_low("abc", False) is None


def _zone(**extra):
    return {"zone_id": "k", "zone_name": "Kitchen", "trvs": [TRV], "temp_sensor": "sensor.kitchen", **extra}


async def test_valve_setpoint_is_corrected_with_the_room_sensor(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.kitchen", "21.0", {"unit_of_measurement": "°C"})
    _thermostat(hass, TRV, 21, 23.0)
    entry = await _setup(hass, {**BASE, "zones": [_zone()]})
    calls = async_mock_service(hass, "climate", "set_temperature")
    controller = entry.runtime_data
    await controller.async_evaluate()
    assert controller.trv_offsets[TRV] == 2.0
    # comfort 21 + 2 °C the valve reads above the room
    assert calls[-1].data["temperature"] == 23.0


async def test_valve_correction_can_be_turned_off(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.kitchen", "21.0", {"unit_of_measurement": "°C"})
    _thermostat(hass, TRV, 18, 23.0)
    entry = await _setup(hass, {**BASE, "zones": [_zone(trv_calibrate=False)]})
    calls = async_mock_service(hass, "climate", "set_temperature")
    await entry.runtime_data.async_evaluate()
    assert TRV not in entry.runtime_data.trv_offsets
    assert calls[-1].data["temperature"] == 21.0


async def test_weekly_valve_exercise(hass: HomeAssistant, freezer) -> None:
    freezer.move_to(dt_util.as_utc(datetime(2026, 12, 14, 10, 1, tzinfo=dt_util.get_default_time_zone())))
    _thermostat(hass, TRV, 21, 21.0)
    entry = await _setup(hass, {**BASE, "zones": [_zone(temp_sensor=None)]})
    calls = async_mock_service(hass, "climate", "set_temperature")
    controller = entry.runtime_data
    await controller.async_evaluate()
    assert controller.exercise_until is not None
    assert calls[-1].data["temperature"] == 30  # the valve's maximum
    _thermostat(hass, TRV, 30, 21.0)
    freezer.tick(timedelta(minutes=6))
    await controller.async_evaluate()
    assert controller.exercise_until is None
    assert calls[-1].data["temperature"] == 21
    # not again the same day
    _thermostat(hass, TRV, 21, 21.0)
    await controller.async_evaluate()
    assert controller.exercise_until is None


async def test_command_that_does_not_arrive_is_reported(hass: HomeAssistant, freezer) -> None:
    _thermostat(hass, BOILER, 18, 20.0)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "notify_targets": ["notify.phone"]})
    async_mock_service(hass, "climate", "set_temperature")
    sent = async_mock_service(hass, "notify", "phone")
    controller = entry.runtime_data
    for _ in range(6):
        await controller.async_evaluate()
        freezer.tick(timedelta(minutes=1))
    await hass.async_block_till_done()
    messages = [c.data["message"] for c in sent if "does not show" in c.data["message"]]
    assert len(messages) == 1
    assert "21 °C" in messages[0]
    # the thermostat takes it: the next failure is reported again
    _thermostat(hass, BOILER, 21, 20.0)
    await controller.async_evaluate()
    assert BOILER not in controller._deliveries


async def test_low_battery_is_reported_once(hass: HomeAssistant) -> None:
    source = MockConfigEntry(domain="test")
    source.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id, identifiers={("test", "trv")}, name="Kitchen valve"
    )
    ent_reg = er.async_get(hass)
    ent_reg.async_get_or_create("climate", "test", "trv", device_id=device.id, suggested_object_id="kitchen_trv")
    ent_reg.async_get_or_create(
        "sensor", "test", "trv_battery", device_id=device.id,
        suggested_object_id="kitchen_trv_battery", original_device_class="battery",
    )
    hass.states.async_set("sensor.kitchen_trv_battery", "15", {"unit_of_measurement": "%"})
    _thermostat(hass, TRV, 21, 21.0)
    entry = await _setup(hass, {**BASE, "zones": [_zone(temp_sensor=None)], "notify_targets": ["notify.phone"]})
    sent = async_mock_service(hass, "notify", "phone")
    controller = entry.runtime_data
    await controller._check_batteries()
    await controller._check_batteries()
    assert [c.data["message"] for c in sent] == ["Kitchen valve: the battery is low (15 %). Change it soon."]
    hass.states.async_set("sensor.kitchen_trv_battery", "100", {"unit_of_measurement": "%"})
    await controller._check_batteries()
    assert controller.battery_low["sensor.kitchen_trv_battery"] is False


def test_own_echo_or_a_person():
    t0 = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    grace = timedelta(seconds=45)
    soon, late = t0 + timedelta(seconds=10), t0 + timedelta(minutes=10)

    def echo(sent, value, by_person=False, now=soon):
        return is_own_echo(sent, value, by_person, grace, now)

    one = [SentCommand(21, t0, before=18, step=0.5)]
    assert not echo([], 21)
    assert echo(one, 21) and echo(one, 21.1)  # rounded by the device
    assert echo(one, 21, now=late)  # a sleeping valve answers late
    assert not echo(one, 26) and not echo(one, 21.5)  # anything else is a person, even seconds later
    # a late poll still shows the value from before; a person choosing it is heard
    assert echo(one, 18) and not echo(one, 18, by_person=True) and not echo(one, 18, now=late)
    # two commands in a row: the first echo may come after the second command
    two = [*one, SentCommand(22, t0 + timedelta(seconds=3), before=18, step=0.5)]
    assert echo(two, 21) and echo(two, 22) and not echo(two, 21, by_person=True)
    # a mode change shows the setpoint stored in the thermostat first
    mode = [SentCommand(21, t0, switches=True), *one]
    assert echo(mode, 16) and not echo(mode, 16, by_person=True) and not echo(mode, 16, now=late)
