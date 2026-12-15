"""Damp rooms: cold and damp, watched rooms without heating, airing advice, mould sensors."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.heatwise.const import DOMAIN
from custom_components.heatwise.smart import airing_advice, airing_minutes, damp_reason, dew_point

from test_integration import BASE, _setup, _thermostat, _tick


def _rh(hass, entity_id, value):
    hass.states.async_set(entity_id, str(value), {"unit_of_measurement": "%", "device_class": "humidity"})


def _t(hass, entity_id, value):
    hass.states.async_set(entity_id, str(value), {"unit_of_measurement": "°C", "device_class": "temperature"})


def test_damp_reason() -> None:
    assert damp_reason(20, 66, 65, 16, None) == "humid"
    assert damp_reason(15, 61, 65, 16, None) == "cold"  # cold walls: 5 % under the limit is enough
    assert damp_reason(17, 61, 65, 16, None) is None
    assert damp_reason(15, 59, 65, 16, None) is None
    # once damp, it stays damp until clearly drier or warmer
    assert damp_reason(20, 63, 65, 16, "humid") == "humid"
    assert damp_reason(20, 61, 65, 16, "humid") is None
    assert damp_reason(16.5, 58, 65, 16, "cold") == "cold"
    assert damp_reason(15, 62, 65, 16, "cold") == "cold"  # not "humid": that margin is only for a humid room
    assert damp_reason(17.5, 58, 65, 16, "cold") is None
    assert damp_reason(None, 70, 65, 16, None) == "humid"
    assert damp_reason(15, None, 65, 16, "cold") == "cold"  # no reading: keep what we had


def test_dew_point_and_airing() -> None:
    assert round(dew_point(20, 50), 1) == 9.3
    assert airing_minutes(-5) == 5 and airing_minutes(5) == 10 and airing_minutes(15) == 15
    assert airing_minutes(None) == 10
    # dry winter air outside: air now, short
    assert "5 minutes" in airing_advice("en", 20, 65, -2, 80, 2.0)
    # warm damp air outside: airing does not help
    assert "dehumidifier" in airing_advice("en", 18, 66, 16, 95, 2.0)
    assert "10 minutes" in airing_advice("en", 18, 66, None, None, 2.0)
    assert "minute" in airing_advice("ro", 20, 65, -2, 80, 2.0)


async def test_cold_damp_room_only_warns(hass: HomeAssistant, freezer) -> None:
    _thermostat(hass, "climate.bed_valve", 15, 15.0)
    _rh(hass, "sensor.bed_rh", 62)
    _t(hass, "sensor.bed_t", 15.0)
    _t(hass, "sensor.out_t", -3)
    _rh(hass, "sensor.out_rh", 85)
    entry = await _setup(
        hass,
        {
            **BASE, "notify_targets": ["notify.phone"], "outdoor_sensor": "sensor.out_t",
            "outdoor_humidity_sensor": "sensor.out_rh",
            "zones": [{"zone_id": "b1", "zone_name": "Bedroom", "trvs": ["climate.bed_valve"],
                       "temp_sensor": "sensor.bed_t", "humidity_sensor": "sensor.bed_rh", "trv_follow_boiler": False}],
        },
    )
    sent = async_mock_service(hass, "notify", "phone")
    async_mock_service(hass, "climate", "set_temperature")
    c = entry.runtime_data
    await c.async_evaluate()
    assert c.humidity_view["b1"]["damp"] == "cold" and not c.mould_risk.get("b1")
    freezer.tick(timedelta(hours=2, minutes=1))
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert c.mould_risk.get("b1") is True
    assert c.plan.zones["b1"].reason != "mould"  # only a message for cold walls
    msg = [m.data["message"] for m in sent]
    assert any("cold and damp" in m and "5 minutes" in m for m in msg), msg
    state = hass.states.get("binary_sensor.heatwise_bedroom_mould_risk")
    assert state is not None and state.state == "on"
    assert state.attributes["damp"] == "cold" and state.attributes["humidity"] == 62.0
    decision = hass.states.get("sensor.heatwise_home_decision")
    assert decision.attributes["mould_risk"] == ["Bedroom"]
    assert decision.attributes["humidity"]["Bedroom"]["risk"] is True


async def test_watched_kitchen(hass: HomeAssistant, freezer) -> None:
    """A room HeatWise does not heat: named after its area, temperature from the same device."""
    other = MockConfigEntry(domain="zha")
    other.add_to_hass(hass)
    area = ar.async_get(hass).async_create("Kitchen")
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=other.entry_id, identifiers={("zha", "kitchen-sensor")}, name="Kitchen TH"
    )
    dr.async_get(hass).async_update_device(device.id, area_id=area.id)
    reg = er.async_get(hass)
    rh = reg.async_get_or_create("sensor", "zha", "k-rh", device_id=device.id, original_device_class="humidity")
    temp = reg.async_get_or_create("sensor", "zha", "k-t", device_id=device.id, original_device_class="temperature")
    _rh(hass, rh.entity_id, 72)
    _t(hass, temp.entity_id, 18.3)
    _t(hass, "sensor.out_t", 2)
    _rh(hass, "sensor.out_rh", 80)
    entry = await _setup(
        hass,
        {**BASE, "notify_targets": ["notify.phone"], "humidity_watch": [rh.entity_id],
         "outdoor_sensor": "sensor.out_t", "outdoor_humidity_sensor": "sensor.out_rh"},
    )
    sent = async_mock_service(hass, "notify", "phone")
    c = entry.runtime_data
    assert c.watched_rooms() == [(rh.entity_id, "Kitchen", temp.entity_id)]
    await c.async_evaluate()
    freezer.tick(timedelta(hours=2, minutes=1))
    await c.async_evaluate()
    await hass.async_block_till_done()
    assert c.mould_risk_names() == ["Kitchen"]
    assert any("72% in Kitchen" in m.data["message"] and "10 minutes" in m.data["message"] for m in sent)
    state = hass.states.get("binary_sensor.heatwise_home_mould_risk_kitchen")
    assert state is not None and state.state == "on"
    assert state.attributes["temperature"] == 18.3
    assert "Kitchen" in c.air_rooms  # the airing hint covers it too
    _rh(hass, rh.entity_id, 55)
    await c.async_evaluate()
    await _tick(hass)
    assert hass.states.get("binary_sensor.heatwise_home_mould_risk_kitchen").state == "off"


async def test_watched_room_options(hass: HomeAssistant) -> None:
    entry = await _setup(hass, {**BASE})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "smart"})
    keys = {str(k) for k in result["data_schema"].schema}
    assert {"humidity_watch", "mould_cold_temp"} <= keys
    assert hass.config_entries.async_get_entry(entry.entry_id).domain == DOMAIN
