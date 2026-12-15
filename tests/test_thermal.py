"""Per-room thermal model: heating strength, dead time, warm-up time and self-correction."""

import math
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.heatwise.thermal import (
    RoomModel,
    adjust_factor,
    learn_gain,
    learn_lag,
    linear_minutes,
    mean_outdoor,
    warmup_minutes,
)

from test_integration import BASE, BOILER, _setup, _thermostat, _tick


def _heat(start: float, outdoor: float, g: float, k: float, hours: float) -> float:
    eq = outdoor + g / k
    return eq + (start - eq) * math.exp(-k * hours)


def test_learn_gain_recovers_the_heating_strength() -> None:
    end = _heat(18.0, 0.0, 2.0, 0.05, 1.5)
    assert abs(learn_gain(None, 18.0, end, 0.0, 1.5, 0.05) - 2.0) < 0.01
    # smoothed with the previous value
    assert abs(learn_gain(1.0, 18.0, end, 0.0, 1.5, 0.05) - (0.7 * 1.0 + 0.3 * 2.0)) < 0.01


def test_learn_gain_rejects_noise() -> None:
    assert learn_gain(None, 18.0, 18.2, 0.0, 1.0, 0.05) is None  # too small a gain
    assert learn_gain(None, 18.0, 20.0, 0.0, 0.1, 0.05) is None  # too short
    assert learn_gain(None, 18.0, 20.0, 0.0, 1.0, 0.0) is None  # cooling not known
    assert learn_gain(None, 10.0, 30.0, 0.0, 0.5, 0.05) is None  # impossible


def test_learn_lag() -> None:
    assert learn_lag(None, 20) == 20
    assert learn_lag(20, 30) == 23.0
    assert learn_lag(None, 500) is None


def test_warmup_follows_the_outdoor_temperature() -> None:
    model = RoomModel(gain=2.0, lag=15)
    mild = warmup_minutes(19.0, 21.0, 10.0, 0.05, model)
    cold = warmup_minutes(19.0, 21.0, -10.0, 0.05, model)
    assert 15 < mild < cold
    # the model agrees with itself: heating that long reaches the target
    hours = (mild - 15) / 60
    assert abs(_heat(19.0, 10.0, 2.0, 0.05, hours) - 21.0) < 0.01
    # too weak for this cold: cannot be reached
    assert warmup_minutes(19.0, 21.0, -25.0, 0.1, model) == math.inf
    # already warm, or nothing learned yet
    assert warmup_minutes(21.5, 21.0, 0.0, 0.05, model) == 0.0
    assert warmup_minutes(19.0, 21.0, 0.0, None, model) is None
    assert warmup_minutes(19.0, 21.0, 0.0, 0.05, RoomModel()) is None
    # the learned correction stretches the lead
    assert warmup_minutes(19.0, 21.0, 10.0, 0.05, RoomModel(gain=2.0, lag=15, factor=1.2)) == mild * 1.2


def test_linear_fallback() -> None:
    assert linear_minutes(19.5, 21.0, 1.5) == 60
    assert linear_minutes(19.5, 21.0, 1.5, 1.5) == 90
    assert linear_minutes(22, 21.0, 1.5) == 0


def test_adjust_factor() -> None:
    assert adjust_factor(1.0, 1.0, None) == 1.15  # one degree short: start earlier
    assert adjust_factor(1.0, 0.1, 60) == 0.9  # warm an hour early: start later
    assert adjust_factor(1.0, 0.0, 10) == 1.0  # on time
    assert adjust_factor(1.55, 2.0, None) == 1.6  # bounded
    assert adjust_factor(0.72, 0.0, 120) == 0.7


def test_model_round_trip() -> None:
    model = RoomModel(gain=2.1, lag=12.5, factor=1.1, warmups=3)
    assert RoomModel.from_dict(model.as_dict()) == model
    assert RoomModel.from_dict(None) == RoomModel()
    assert RoomModel.from_dict({"factor": 9}).factor == 1.6
    assert mean_outdoor([1.0, 2.0], 5.0) == 1.5
    assert mean_outdoor([], 5.0) == 5.0


async def test_learns_strength_and_dead_time(hass: HomeAssistant, freezer) -> None:
    hass.states.async_set("sensor.outdoor", "0", {"unit_of_measurement": "°C"})
    _thermostat(hass, BOILER, 21, 19.0)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "outdoor_sensor": "sensor.outdoor"})
    controller = entry.runtime_data
    controller.set_control(False)
    controller.cool_rates["house"] = 0.05
    await _tick(hass)
    assert "house" in controller._heat_sessions
    # 20 minutes before the room starts to move
    freezer.tick(timedelta(minutes=20))
    _thermostat(hass, BOILER, 21, 19.0)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    freezer.tick(timedelta(minutes=10))
    _thermostat(hass, BOILER, 21, 19.3)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert controller._heat_sessions["house"].moved_at is not None
    freezer.tick(timedelta(minutes=50))
    _thermostat(hass, BOILER, 21, 21.0)
    await hass.async_block_till_done()
    await _tick(hass, 60)
    assert "house" not in controller._heat_sessions
    model = controller.models["house"]
    assert model.warmups == 1
    assert 15 < model.lag < 35
    assert 1.5 < model.gain < 3.5
    # rooms without their own model borrow the house's heating strength
    assert controller.model("kitchen").gain == model.gain
    attrs = hass.states.get("sensor.heatwise_home_decision").attributes
    assert attrs["thermal_model"]["Home"]["heating_strength"] == model.gain


async def test_preheat_starts_earlier_on_a_cold_day(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.outdoor", "10", {"unit_of_measurement": "°C"})
    _thermostat(hass, BOILER, 18, 19.0)
    start = dt_util.utcnow() + timedelta(minutes=70)
    hass.states.async_set("schedule.heat", "off", {"next_event": start})
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "schedule_entity": "schedule.heat", "outdoor_sensor": "sensor.outdoor"}
    )
    controller = entry.runtime_data
    controller.cool_rates["house"] = 0.05
    controller.models["house"] = RoomModel(gain=3.5, lag=10)
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    # mild outside: ~50 minutes are enough, not yet
    assert controller.plan.house_reason == "schedule_eco"
    hass.states.async_set("sensor.outdoor", "-12", {"unit_of_measurement": "°C"})
    await hass.async_block_till_done()
    await _tick(hass)
    assert controller.plan.house_reason == "preheat"


async def test_preheat_learns_it_started_too_late(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 18, 19.5)
    soon = dt_util.utcnow() + timedelta(minutes=40)
    hass.states.async_set("schedule.heat", "off", {"next_event": soon})
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER, "schedule_entity": "schedule.heat"})
    controller = entry.runtime_data
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    assert controller.plan.house_reason == "preheat"
    # comfort starts and the room is a degree short
    hass.states.async_set("schedule.heat", "on", {"next_event": soon + timedelta(hours=2)})
    _thermostat(hass, BOILER, 21, 20.0)
    await hass.async_block_till_done()
    await _tick(hass)
    assert controller.models["house"].factor > 1.0
