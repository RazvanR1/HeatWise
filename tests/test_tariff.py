"""Time-of-use electricity tariff."""

from datetime import datetime

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util import dt as dt_util
from test_integration import BASE, _setup

from custom_components.heatwise.smart import parse_tariff, tariff_next_change, tariff_price

DAY_NIGHT = "07:00-22:00=1.20; 22:00-07:00=0.75"


def test_parse_and_price() -> None:
    tariff = parse_tariff(DAY_NIGHT)
    assert tariff == [(420, 1320, 1.2), (1320, 420, 0.75)]
    assert tariff_price(tariff, 6 * 60 + 59) == 0.75
    assert tariff_price(tariff, 7 * 60) == 1.2
    assert tariff_price(tariff, 23 * 60) == 0.75
    assert tariff_next_change(tariff, 6 * 60) == 60
    assert tariff_next_change(tariff, 23 * 60) == 8 * 60
    # lines and a decimal comma, 24:00, gaps
    peak = parse_tariff("17:00-21:00=2,1\n21:00-24:00=0.9")
    assert tariff_price(peak, 18 * 60) == 2.1 and tariff_price(peak, 23 * 60 + 59) == 0.9
    assert tariff_price(peak, 10 * 60) is None
    assert parse_tariff("") == [] and parse_tariff(None) == []
    for bad in ("7-22=1", "07:00-07:00=1", "25:00-02:00=1", "07:00-22:00", "07:00-22:00=abc"):
        with pytest.raises(ValueError):
            parse_tariff(bad)


async def test_price_now_follows_the_tariff(hass: HomeAssistant, freezer) -> None:
    hass.states.async_set("binary_sensor.workday", "on")
    entry = await _setup(hass, {**BASE, "electricity_price": 1.0, "electricity_tariff": "17:00-21:00=2.0",
                                "electricity_price_offday": 0.5, "workday_sensor": "binary_sensor.workday"})
    c = entry.runtime_data
    tz = dt_util.get_default_time_zone()
    freezer.move_to(datetime(2026, 12, 15, 18, 30, tzinfo=tz))
    assert c.electricity_tariff_now() == (2.0, "tariff")
    assert c.electricity_next_change() == datetime(2026, 12, 15, 21, 0, tzinfo=tz)
    freezer.move_to(datetime(2026, 12, 15, 10, 0, tzinfo=tz))
    assert c.electricity_tariff_now() == (1.0, "flat")
    hass.states.async_set("binary_sensor.workday", "off")
    assert c.electricity_tariff_now() == (0.5, "day_off")
    hass.states.async_set("sensor.el_price", "1.5")
    hass.config_entries.async_update_entry(entry, options={**entry.options, "electricity_price_entity": "sensor.el_price"})
    await hass.async_block_till_done()
    assert entry.runtime_data.electricity_tariff_now() == (1.5, "sensor")


async def test_options_check_the_tariff(hass: HomeAssistant) -> None:
    entry = await _setup(hass, {**BASE})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"next_step_id": "hybrid"})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"hybrid_mode": "auto", "electricity_tariff": "day=1"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"electricity_tariff": "invalid_tariff"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"hybrid_mode": "auto", "electricity_tariff": DAY_NIGHT}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["electricity_tariff"] == DAY_NIGHT
    # the reload after the options leaves a debounced evaluation behind: stop it
    await hass.async_block_till_done()
    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
