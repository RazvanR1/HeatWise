"""Rooms linked to their own people: away, nearby and arrival by their presence alone."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service
from test_integration import BASE, BOILER, _setup, _thermostat, _tick

from custom_components.heatwise import engine

SON_TRV = "climate.son_trv"
SON_DIST = "sensor.home_son_distance"


def test_engine_room_people_decide_the_room() -> None:
    cfg = engine.ZoneConfig("s1", "Son", has_trv=True)
    house = engine.HouseState(anyone_home=True)
    # parents home, son away: only his room is set back
    st = engine.ZoneState(schedule_on=True, presence=engine.Presence(anyone_home=False))
    assert engine.zone_target(cfg, st, house, False, True) == (16.0, "people_away")
    st.presence.long_away_temp = 12.0
    assert engine.zone_target(cfg, st, house, False, True) == (12.0, "people_long_away")
    st.presence.nearby = True
    assert engine.zone_target(cfg, st, house, False, True) == (18.0, "people_nearby")
    st.presence.arriving = True
    assert engine.zone_target(cfg, st, house, False, True) == (21.0, "people_arriving")
    # son home while the rest of the house is away: his room keeps its schedule
    house = engine.HouseState(anyone_home=False)
    st = engine.ZoneState(schedule_on=True, presence=engine.Presence(anyone_home=True))
    assert engine.zone_target(cfg, st, house, False, None) == (21.0, "schedule_comfort")
    # a room without its own people follows the house
    assert engine.zone_target(cfg, engine.ZoneState(schedule_on=True), house, False, None) == (16.0, "away")
    assert engine.explain("people_away", "en") == "This room's people are away"
    assert engine.explain("people_away", "ro").startswith("Cei din camera")


def test_engine_room_people_away_is_a_setback_for_the_boiler_boost() -> None:
    house_cfg = engine.ZoneConfig("house", "Home", is_house=True)
    son = engine.ZoneConfig("s1", "Son", has_trv=True)
    states = {
        "house": engine.ZoneState(room_temp=20.0, schedule_on=True),
        "s1": engine.ZoneState(room_temp=15.0, schedule_on=True, presence=engine.Presence(anyone_home=False)),
    }
    plan = engine.evaluate(house_cfg, [son], states, engine.HouseState(anyone_home=True), engine.HybridConfig())
    zp = plan.zones["s1"]
    assert (zp.target, zp.reason) == (16.0, "people_away")
    # 15 is below 16 - margin: the valve still keeps the empty room at its away level
    assert zp.trv_target == 16.0 + engine.TRV_BOOST


def _son_zone(**extra) -> dict:
    return {
        "zone_id": "s1",
        "zone_name": "Son",
        "trvs": [SON_TRV],
        "persons": ["person.son"],
        **extra,
    }


async def test_room_follows_its_person_while_the_house_is_home(hass: HomeAssistant) -> None:
    hass.states.async_set("person.dad", "home")
    hass.states.async_set("person.son", "not_home")
    _thermostat(hass, BOILER, 21, 20.5)
    _thermostat(hass, SON_TRV, 21, 19.0)
    entry = await _setup(
        hass,
        {
            **BASE,
            "boiler_entity": BOILER,
            "persons": ["person.dad", "person.son"],
            "zones": [_son_zone(), {"zone_id": "o1", "zone_name": "Office", "trvs": ["climate.office_trv"]}],
        },
    )
    _thermostat(hass, "climate.office_trv", 21, 19.0)
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    plan = entry.runtime_data.plan
    assert plan.house_reason == "home"
    assert (plan.zones["s1"].target, plan.zones["s1"].reason) == (16, "people_away")
    assert plan.zones["o1"].reason == "home"
    attrs = hass.states.get("climate.heatwise_son").attributes
    assert attrs["reason"] == "people_away"
    assert attrs["people_home"] is False
    assert "people_home" not in hass.states.get("climate.heatwise_office").attributes

    hass.states.async_set("person.son", "home")
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.zones["s1"].reason == "home"


async def test_room_waits_the_away_delay_after_its_person_leaves(hass: HomeAssistant, freezer) -> None:
    hass.states.async_set("person.son", "home")
    _thermostat(hass, SON_TRV, 21, 20.0)
    entry = await _setup(hass, {**BASE, "away_delay": 10, "zones": [_son_zone()]})
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    hass.states.async_set("person.son", "not_home")
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.zones["s1"].reason == "home"
    freezer.tick(timedelta(minutes=11))
    await entry.runtime_data.async_evaluate()
    assert entry.runtime_data.plan.zones["s1"].reason == "people_away"


async def test_room_warms_up_when_its_person_heads_home(hass: HomeAssistant) -> None:
    hass.states.async_set("person.dad", "home")
    hass.states.async_set("person.son", "not_home")
    hass.states.async_set(SON_DIST, "150", {"unit_of_measurement": "km"})
    _thermostat(hass, SON_TRV, 16, 16.0)
    entry = await _setup(
        hass,
        {**BASE, "persons": ["person.dad", "person.son"], "arrival_km": 20, "nearby_km": 5,
         "zones": [_son_zone(arrival_sensors=[SON_DIST])]},
    )
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    assert entry.runtime_data.plan.zones["s1"].reason == "people_away"
    hass.states.async_set(SON_DIST, "12", {"unit_of_measurement": "km"})
    await hass.async_block_till_done()
    await _tick(hass)
    zp = entry.runtime_data.plan.zones["s1"]
    assert (zp.target, zp.reason) == (21, "people_arriving")
    # the house is home all along: its own arrival watcher is not involved
    assert entry.runtime_data.arrival.until is None


async def test_room_people_nearby_and_long_away(hass: HomeAssistant) -> None:
    hass.states.async_set("person.dad", "home")
    hass.states.async_set("person.son", "not_home")
    hass.states.async_set(SON_DIST, "3", {"unit_of_measurement": "km", "device_class": "distance"})
    hass.states.async_set("sensor.home_son_direction_of_travel", "away_from")
    entry = await _setup(
        hass,
        {**BASE, "persons": ["person.dad", "person.son"], "nearby_km": 5,
         "long_away_hours": 24, "long_away_temp": 13,
         "zones": [_son_zone(arrival_sensors=[SON_DIST])]},
    )
    async_mock_service(hass, "climate", "set_temperature")
    _thermostat(hass, SON_TRV, 16, 16.0)
    await _tick(hass)
    assert entry.runtime_data.plan.zones["s1"].reason == "people_nearby"
    hass.states.async_set(SON_DIST, "300", {"unit_of_measurement": "km", "device_class": "distance"})
    await hass.async_block_till_done()
    await _tick(hass)
    assert entry.runtime_data.plan.zones["s1"].reason == "people_away"
    # a day later his room goes down further, the house stays home
    controller = entry.runtime_data
    controller._zone_empty_since["s1"] = dt_util.utcnow() - timedelta(hours=25)
    await controller.async_evaluate()
    zp = controller.plan.zones["s1"]
    assert (zp.target, zp.reason) == (13, "people_long_away")
    assert controller.plan.house_reason == "home"
    # he comes home: the room is back on its schedule and the clock is cleared
    hass.states.async_set("person.son", "home")
    await hass.async_block_till_done()
    await _tick(hass)
    assert controller.plan.zones["s1"].reason == "home"
    assert "s1" not in controller._zone_empty_since


async def test_zone_people_in_the_options_form(hass: HomeAssistant) -> None:
    entry = await _setup(hass, {**BASE, "zones": [{"zone_id": "s1", "zone_name": "Son", "trvs": [SON_TRV]}]})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "edit_zone"})
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"zone_id": "s1"})
    assert "persons" in {str(k) for k in result["data_schema"].schema}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"zone_name": "Son", "trvs": [SON_TRV], "persons": ["person.son"], "arrival_sensors": [SON_DIST],
         "trv_follow_boiler": False, "trv_calibrate": True, "trv_exercise": True},
    )
    zone = entry.options["zones"][0]
    assert zone["persons"] == ["person.son"]
    assert zone["arrival_sensors"] == [SON_DIST]
    # the options update reloads the entry, whose new controller schedules an evaluation:
    # unload it so no timer is left behind when the test ends
    await hass.async_block_till_done()
    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


def test_distance_sensor_and_status_of_a_person() -> None:
    from custom_components.heatwise.smart import distance_sensor_for, person_status

    sensors = ["sensor.home_razvan_distance", "sensor.home_hajni_distance"]
    persons = ["person.razvan", "person.hajni"]
    assert distance_sensor_for("person.hajni", "Hajni", sensors, persons) == "sensor.home_hajni_distance"
    # matched by the name when the person's entity id is different
    assert distance_sensor_for("person.p2", "Razvan", sensors, persons) == "sensor.home_razvan_distance"
    assert distance_sensor_for("person.x", "X", sensors, persons) is None
    # one person, one sensor: they belong together
    assert distance_sensor_for("person.x", "X", ["sensor.home_distance"], ["person.x"]) == "sensor.home_distance"
    assert person_status("home", 0.0, 5, False) == "home"
    assert person_status("not_home", 3.0, 5, False) == "nearby"
    assert person_status("not_home", 3.0, 0, False) == "away"
    assert person_status("Work", 30.0, 5, True) == "arriving"
    assert person_status("unavailable", None, 5, False) == "unknown"


async def test_room_people_status_for_the_panel(hass: HomeAssistant, hass_ws_client) -> None:
    hass.states.async_set("person.dad", "home", {"friendly_name": "Dad"})
    hass.states.async_set("person.son", "University", {"friendly_name": "Son"})
    hass.states.async_set(SON_DIST, "150000", {"unit_of_measurement": "m"})
    _thermostat(hass, SON_TRV, 16, 16.0)
    entry = await _setup(
        hass,
        {**BASE, "persons": ["person.dad", "person.son"], "arrival_km": 20, "nearby_km": 5,
         "zones": [_son_zone(arrival_sensors=[SON_DIST])]},
    )
    async_mock_service(hass, "climate", "set_temperature")
    await _tick(hass)
    controller = entry.runtime_data
    assert controller.people_status("s1") == [
        {"entity": "person.son", "name": "Son", "status": "away", "km": 150.0, "place": "University"}
    ]
    house = controller.people_status()
    assert [p["status"] for p in house] == ["home", "away"]
    hass.states.async_set("person.son", "not_home", {"friendly_name": "Son"})
    hass.states.async_set(SON_DIST, "12000", {"unit_of_measurement": "m"})
    await hass.async_block_till_done()
    await _tick(hass)
    son = controller.people_status("s1")[0]
    assert (son["status"], son["place"]) == ("arriving", None)

    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "heatwise/status"})
    msg = await client.receive_json()
    zones = msg["result"]["houses"][0]["zones"]
    assert [p["entity"] for p in zones[0]["people"]] == ["person.dad", "person.son"]
    assert zones[1]["people"][0]["status"] == "arriving"
