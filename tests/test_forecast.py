"""Outdoor-aware warm-up rates, the weather forecast and long absences."""

from datetime import UTC, datetime, timedelta

from homeassistant.core import HomeAssistant, SupportsResponse
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.heatwise import engine
from custom_components.heatwise.smart import (
    add_sample,
    forecast_at,
    forecast_window,
    parse_forecast,
    rate_for,
)

from test_integration import AC, BASE, BOILER, TRV, _setup, _thermostat, _tick

NOW = datetime(2026, 12, 9, 5, 0, tzinfo=UTC)


# ------------------------------------------------------------------ helpers
def test_rate_follows_the_outdoor_temperature() -> None:
    samples: list[list[float]] = []
    for outdoor, rate in ((-4, 0.8), (0, 1.0), (4, 1.2), (8, 1.4)):
        samples = add_sample(samples, outdoor, rate)
    assert rate_for(samples, -4, 1.1) == 0.8
    assert rate_for(samples, 8, 1.1) == 1.4
    # far outside what was seen: held 5 °C beyond the range
    assert rate_for(samples, -30, 1.1) == rate_for(samples, -9, 1.1) == 0.55
    # no outdoor reading or too few warm-ups: the smoothed rate
    assert rate_for(samples, None, 1.1) == 1.1
    assert rate_for(samples[:3], 0, 1.1) == 1.1


def test_rate_ignores_a_narrow_or_upside_down_spread() -> None:
    narrow = [[5.0, 1.0], [5.5, 1.4], [6.0, 1.2], [6.5, 1.1]]
    assert rate_for(narrow, -5, 1.2) == 1.2
    # faster when colder is noise (sun, cooking): the line is kept flat
    upside = [[-4.0, 1.6], [0.0, 1.4], [4.0, 1.2], [8.0, 1.0]]
    assert rate_for(upside, -4, 1.3) == rate_for(upside, 8, 1.3) == 1.3


def test_samples_keep_only_the_newest() -> None:
    samples = None
    for i in range(40):
        samples = add_sample(samples, float(i), 1.0, keep=30)
    assert len(samples) == 30 and samples[0][0] == 10.0
    assert add_sample(samples, None, 1.0, keep=30) == samples


def test_forecast_parsing_and_lookups() -> None:
    items = [
        {"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": t}
        for h, t in ((2, 4.0), (0, 1.0), (1, 2.5), (3, "x"))
    ] + [{"datetime": "nonsense", "temperature": 3}, "junk"]
    points = parse_forecast(items)
    assert [t for _, t in points] == [1.0, 2.5, 4.0]
    assert forecast_at(points, NOW + timedelta(minutes=70)) == 2.5
    assert forecast_at(points, NOW + timedelta(hours=8)) is None
    assert forecast_window(points, NOW + timedelta(minutes=10), 2) == [1.0, 2.5, 4.0]
    assert forecast_window(points, NOW + timedelta(hours=2), 1) == [4.0]


# ------------------------------------------------------------------- engine
def test_warm_off_from_the_forecast() -> None:
    house = engine.HouseState(outdoor_temp=15.0, warm_off_threshold=17.0, outdoor_ahead_min=17.5)
    assert engine.decide_warm_off(house)
    assert engine.warm_soon(house)
    house.outdoor_ahead_min = 16.0  # one of the coming hours stays cool
    assert not engine.decide_warm_off(house)
    # once stopped, the forecast keeps it stopped (1 °C hysteresis)
    house.previous_warm_off = True
    house.outdoor_ahead_min = 16.5
    assert engine.decide_warm_off(house)
    cfg = engine.ZoneConfig("house", "Home", is_house=True)
    plan = engine.evaluate(
        cfg, [], {"house": engine.ZoneState(room_temp=20)},
        engine.HouseState(outdoor_temp=15.0, warm_off_threshold=17.0, outdoor_ahead_min=18.0),
        engine.HybridConfig(),
    )
    assert plan.warm_off and plan.source_reason == "warm_soon"


def test_source_looks_at_the_coming_hours() -> None:
    hybrid = engine.HybridConfig(ac_threshold=8.0)
    cold_now = engine.HouseState(outdoor_temp=6.0)
    assert engine.decide_source(cold_now, hybrid, True)[0] == engine.SOURCE_BOILER
    cold_now.outdoor_ahead_mean = 12.0  # a mild day is coming: (6 + 12) / 2 = 9
    assert engine.decide_source(cold_now, hybrid, True)[0] == engine.SOURCE_AC
    # never below the AC's own limit, whatever the forecast says
    frozen = engine.HouseState(outdoor_temp=-20.0, outdoor_ahead_mean=12.0)
    assert engine.decide_source(frozen, hybrid, True)[1] == "too_cold_for_ac"


def test_long_absence_lowers_further_but_keeps_frost_and_arrival() -> None:
    cfg = engine.ZoneConfig("house", "Home", is_house=True)
    st = engine.ZoneState(schedule_on=True)
    house = engine.HouseState(anyone_home=False, long_away_temp=14.0)
    assert engine.zone_target(cfg, st, house, False, None) == (14.0, "long_away")
    house.long_away_temp = 3.0
    assert engine.zone_target(cfg, st, house, False, None) == (7.0, "long_away")
    house.long_away_temp = 18.0  # higher than away: away wins
    assert engine.zone_target(cfg, st, house, False, None) == (16.0, "away")
    house.long_away_temp, house.arriving = 14.0, True
    assert engine.zone_target(cfg, st, house, False, None) == (21.0, "arriving")
    assert engine.explain("long_away", "ro").startswith("Nu e nimeni acasă de mult")


def test_preheat_in_an_ac_room_uses_the_radiator_only() -> None:
    house_cfg = engine.ZoneConfig("house", "Home", is_house=True)
    bed = engine.ZoneConfig("b", "Bedroom", has_ac=True, has_trv=True)
    states = {
        "house": engine.ZoneState(room_temp=19.0, schedule_on=False),
        "b": engine.ZoneState(room_temp=17.0, schedule_on=False, preheat=True),
    }
    house = engine.HouseState(anyone_home=True, outdoor_temp=12.0)
    plan = engine.evaluate(house_cfg, [bed], states, house, engine.HybridConfig(mode=engine.HYBRID_AC))
    zp = plan.zones["b"]
    assert zp.reason == "preheat"
    assert zp.ac_action == engine.AC_NONE
    assert zp.trv_target == 22.0  # comfort + valve boost: the valve opens
    assert plan.boiler_target == 21.0  # and the boiler runs for it
    # at the schedule the AC takes over as before
    states["b"] = engine.ZoneState(room_temp=17.0, schedule_on=True)
    plan = engine.evaluate(house_cfg, [bed], states, house, engine.HybridConfig(mode=engine.HYBRID_AC))
    assert plan.zones["b"].ac_action == engine.AC_HEAT


# -------------------------------------------------------------- integration
def _forecast(hass: HomeAssistant, temps: list[float]) -> list:
    start = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    items = [
        {"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": t}
        for i, t in enumerate(temps)
    ]
    hass.states.async_set("weather.home", "cloudy", {"temperature": temps[0]})
    return async_mock_service(
        hass, "weather", "get_forecasts",
        response={"weather.home": {"forecast": items}},
        supports_response=SupportsResponse.ONLY,
    )


async def test_forecast_is_fetched_and_used_for_preheat(hass: HomeAssistant) -> None:
    calls = _forecast(hass, [0.0, -2.0, -6.0, -6.0])
    _thermostat(hass, BOILER, 18, 19.5)
    next_on = dt_util.utcnow().replace(minute=0, second=0, microsecond=0) + timedelta(hours=2)
    hass.states.async_set("schedule.heat", "off", {"next_event": next_on})
    entry = await _setup(
        hass, {**BASE, "boiler_entity": BOILER, "schedule_entity": "schedule.heat", "weather_entity": "weather.home"}
    )
    c = entry.runtime_data
    async_mock_service(hass, "climate", "set_temperature")
    c.heat_rates["house"] = 1.0
    c.heat_samples["house"] = [[-6.0, 0.5], [-2.0, 0.7], [2.0, 0.9], [6.0, 1.1]]
    await _tick(hass)
    assert calls and calls[0].data == {"entity_id": "weather.home", "type": "hourly"}
    assert c._outdoor_at(next_on) == -6.0
    assert c.heat_rate("house", c._outdoor_at(next_on)) == 0.5
    # 1.5 °C at 0.5 °C/h takes 3 h, more than the 2 h left: warming already
    assert c.plan.house_reason == "preheat"
    # fetched again only after half an hour
    await _tick(hass, 60)
    assert len(calls) == 1
    assert c.diagnostics()["forecast"]["entity"] == "weather.home"


async def test_without_forecast_nothing_changes(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 18, 19.5)
    entry = await _setup(hass, {**BASE, "boiler_entity": BOILER})
    await _tick(hass)
    assert entry.runtime_data.forecast == []
    assert entry.runtime_data._outdoor_ahead() == (None, None)


async def test_long_absence_after_hours(hass: HomeAssistant, freezer) -> None:
    hass.states.async_set("person.a", "not_home")
    entry = await _setup(
        hass, {**BASE, "persons": ["person.a"], "long_away_hours": 24, "long_away_temp": 13}
    )
    await _tick(hass)
    assert entry.runtime_data.plan.house_reason == "away"
    freezer.tick(timedelta(hours=25))
    await _tick(hass, 60)
    await _tick(hass, 120)
    plan = entry.runtime_data.plan
    assert (plan.house_reason, plan.boiler_target) == ("long_away", 13)
    hass.states.async_set("person.a", "home")
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.house_reason == "home"
    assert entry.runtime_data._empty_since is None


async def test_preheat_through_the_valve_of_an_ac_room(hass: HomeAssistant) -> None:
    _thermostat(hass, BOILER, 19, 19.5)
    _thermostat(hass, AC, 21, 17, state="off", step=1)
    _thermostat(hass, TRV, 17, 17)
    hass.states.async_set("sensor.bed", "17", {"unit_of_measurement": "°C", "device_class": "temperature"})
    soon = dt_util.utcnow() + timedelta(minutes=40)
    hass.states.async_set("schedule.bed", "off", {"next_event": soon})
    entry = await _setup(
        hass,
        {
            **BASE,
            "boiler_entity": BOILER,
            "zones": [{"zone_id": "b1", "zone_name": "Bedroom", "acs": [AC], "trvs": [TRV],
                       "temp_sensor": "sensor.bed", "schedule_entity": "schedule.bed"}],
        },
    )
    temps = async_mock_service(hass, "climate", "set_temperature")
    modes = async_mock_service(hass, "climate", "set_hvac_mode")
    await _tick(hass)
    c = entry.runtime_data
    assert c.preheating["b1"] is True
    zp = c.plan.zones["b1"]
    assert zp.reason == "preheat" and zp.ac_action != engine.AC_HEAT
    assert not any(call.data.get("entity_id") in (AC, [AC]) for call in modes if call.data.get("hvac_mode") == "heat")
    assert any(call.data.get("entity_id") in (TRV, [TRV]) for call in temps)
