"""Diagnostics for HeatWise."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant

from . import HeatWiseConfigEntry
from .const import CONF_ARRIVAL_SENSORS, CONF_NOTIFY, CONF_NOTIFY_WINDOW_TARGETS, CONF_PERSONS

# Diagnostics get attached to public issues: leave out everything that names people.
TO_REDACT = {
    CONF_PERSONS,
    CONF_NOTIFY,
    CONF_NOTIFY_WINDOW_TARGETS,
    CONF_ARRIVAL_SENSORS,
    CONF_NAME,
    "who",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HeatWiseConfigEntry
) -> dict[str, Any]:
    controller = entry.runtime_data
    return async_redact_data(
        {"config": controller.config, "state": controller.diagnostics()}, TO_REDACT
    )
