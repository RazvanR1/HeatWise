"""Temperature units: HeatWise works in °C inside and converts at the edges.

Readings from sensors, thermostats and the weather come in the unit they are
shown in (the unit set in Home Assistant unless the entity says otherwise) and
are turned into °C. Setpoints sent to thermostats go out in the unit set in
Home Assistant. The settings are stored in °C and shown in the unit set in
Home Assistant.
"""

from __future__ import annotations

from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.util.unit_conversion import TemperatureConverter

try:  # Home Assistant 2025.x and newer
    from homeassistant.util.unit_conversion import TemperatureDeltaConverter

    _convert_interval = TemperatureDeltaConverter.convert
except ImportError:  # pragma: no cover - older Home Assistant
    _convert_interval = TemperatureConverter.convert_interval

CELSIUS = UnitOfTemperature.CELSIUS
_UNITS = {unit.value for unit in UnitOfTemperature}


def ha_unit(hass: HomeAssistant) -> str:
    """The temperature unit set in Home Assistant."""
    return hass.config.units.temperature_unit or CELSIUS


def is_celsius(unit: str | None) -> bool:
    return unit is None or unit == CELSIUS or unit not in _UNITS


def to_celsius(value: float | None, unit: str | None) -> float | None:
    if value is None or is_celsius(unit):
        return value
    return TemperatureConverter.convert(value, unit, CELSIUS)


def from_celsius(value: float | None, unit: str | None) -> float | None:
    if value is None or is_celsius(unit):
        return value
    return TemperatureConverter.convert(value, CELSIUS, unit)


def interval_to_celsius(value: float | None, unit: str | None) -> float | None:
    """A temperature difference (an offset, a drop) in °C."""
    if value is None or is_celsius(unit):
        return value
    return _convert_interval(value, unit, CELSIUS)


def interval_from_celsius(value: float | None, unit: str | None) -> float | None:
    if value is None or is_celsius(unit):
        return value
    return _convert_interval(value, CELSIUS, unit)


def unit_symbol(unit: str | None) -> str:
    return unit if unit in _UNITS else CELSIUS
