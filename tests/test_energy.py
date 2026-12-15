"""Running totals and prices for the Energy dashboard."""

from datetime import timedelta

from homeassistant.core import HomeAssistant
from test_integration import AC, BASE, _setup, _thermostat, _tick

POWER = {"unit_of_measurement": "W", "device_class": "power"}


async def _house(hass: HomeAssistant):
    _thermostat(hass, AC, 21, 18, state="heat", step=1)
    hass.states.async_set("sensor.boiler_power", "4", POWER)
    hass.states.async_set("sensor.ac_power", "0", POWER)
    return await _setup(
        hass,
        {
            **BASE, "control": False, "boiler_power_sensor": "sensor.boiler_power", "burner_threshold": 30,
            "gas_rate": 2.0, "gas_kwh_per_m3": 10.0, "gas_price": 0.3,
            "electricity_price": 1.0, "electricity_tariff": "22:00-07:00=0.5",
            "zones": [{"zone_id": "l1", "zone_name": "Living", "acs": [AC],
                       "ac_power_sensors": ["sensor.ac_power"], "trv_follow_boiler": False}],
        },
    )


async def test_totals_for_the_energy_dashboard(hass: HomeAssistant, freezer) -> None:
    await hass.config.async_set_time_zone("Europe/Bucharest")
    freezer.move_to("2026-12-31 23:00:00+02:00")
    entry = await _house(hass)
    await _tick(hass, 70)
    # 30 minutes of burner: 1 m³, 3 RON; 30 minutes of AC at 1 kW in the night tariff: 0.5 kWh, 0.25 RON
    hass.states.async_set("sensor.boiler_power", "65", POWER)
    hass.states.async_set("sensor.ac_power", "1000", POWER)
    await hass.async_block_till_done()
    for _ in range(2):
        freezer.tick(timedelta(minutes=15))
        hass.states.async_set("sensor.ac_power", "1001", POWER)
        await hass.async_block_till_done()
    hass.states.async_set("sensor.boiler_power", "5", POWER)
    hass.states.async_set("sensor.ac_power", "0", POWER)
    await hass.async_block_till_done()
    await _tick(hass, 70)

    def val(eid):
        return float(hass.states.get(eid).state)

    assert abs(val("sensor.heatwise_home_gas_cost_total") - 3.0) < 0.05
    assert abs(val("sensor.heatwise_home_ac_heating_energy_total") - 0.5) < 0.01
    assert abs(val("sensor.heatwise_home_ac_heating_cost_total") - 0.25) < 0.01
    assert abs(val("sensor.heatwise_home_heating_cost_total") - 3.25) < 0.06
    energy = hass.states.get("sensor.heatwise_home_ac_heating_energy_total").attributes
    assert energy["state_class"] == "total_increasing" and energy["device_class"] == "energy"
    cost = hass.states.get("sensor.heatwise_home_gas_cost_total").attributes
    assert cost["state_class"] == "total" and cost["device_class"] == "monetary" and "last_reset" not in cost
    # prices in the units the Energy dashboard asks for
    gas = hass.states.get("sensor.heatwise_home_gas_price")
    assert float(gas.state) == 3.0 and gas.attributes["unit_of_measurement"].endswith("/m³")
    el = hass.states.get("sensor.heatwise_home_electricity_price")
    assert float(el.state) == 0.5 and el.attributes["from"] == "tariff"
    assert el.attributes["unit_of_measurement"].endswith("/kWh")

    # a new year resets the periods, not the totals, and they survive a restart
    freezer.move_to("2027-01-01 08:00:00+02:00")
    entry.runtime_data._add_period("ac_kwh", 0.0)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    c = entry.runtime_data
    assert c.period_value("ac_kwh", "year") == 0
    assert abs(c.total_value("ac_kwh") - 0.5) < 0.01
    assert abs(c.total_value("gas_cost") - 3.0) < 0.05
    await _tick(hass, 70)
    assert float(hass.states.get("sensor.heatwise_home_electricity_price").state) == 1.0


async def test_totals_start_from_this_year(hass: HomeAssistant, freezer, hass_storage) -> None:
    """Updating from 1.6: the totals begin with what this year counted, not at zero."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.heatwise.const import DOMAIN

    freezer.move_to("2026-12-15 12:00:00+02:00")
    entry = MockConfigEntry(domain=DOMAIN, title="Home", data={"name": "Home"},
                            options={**BASE, "boiler_power_sensor": "sensor.p", "gas_price": 0.25})
    year = {"ac_kwh": 40.0, "ac_cost": 46.4, "gas_cost": 120.0, "dhw_m3": 3.0, "dhw_cost": 8.0}
    hass_storage[f"heatwise.{entry.entry_id}"] = {
        "version": 1, "key": f"heatwise.{entry.entry_id}",
        "data": {"periods_version": 2, "gas": {"total_m3": 140.0},
                 "periods": {"keys": {"year": "2026"}, "values": {"year": year}}},
    }
    hass.states.async_set("sensor.p", "3", POWER)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.totals == {**year, "heater_kwh": 0.0, "heater_cost": 0.0}
