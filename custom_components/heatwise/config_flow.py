"""Config and options flow for HeatWise."""

from __future__ import annotations

import math
import uuid
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from . import engine
from .const import (
    CONF_AC_ENERGY_CLASS,
    CONF_AC_HEAT_W,
    CONF_AC_INPUT_W,
    CONF_AC_MIN_OUTDOOR,
    CONF_AC_MODEL,
    CONF_AC_OFFSET,
    CONF_AC_THRESHOLD,
    CONF_ARRIVAL_KM,
    CONF_ARRIVAL_SENSORS,
    CONF_AWAY,
    CONF_AWAY_DELAY,
    CONF_BOILER,
    CONF_BOILER_EFFICIENCY_PCT,
    CONF_BOILER_MODEL,
    CONF_BOILER_POWER,
    CONF_BOILER_POWER_KW,
    CONF_BOILER_TYPE,
    CONF_BURNER_THRESHOLD,
    CONF_FLAME_SENSOR,
    CONF_MODULATION_SENSOR,
    CONF_HOT_WATER_SENSOR,
    CONF_BURNER_FROM_THERMOSTAT,
    CONF_FALLBACK,
    CONF_FALLBACK_TEMP,
    CONF_FALLBACK_PRESET,
    CONF_FALLBACK_ON_STOP,
    FALLBACK_KEEP,
    FALLBACK_TEMP,
    FALLBACK_PRESET,
    CONF_COMFORT,
    CONF_ECO,
    CONF_EL_PRICE,
    CONF_EL_PRICE_OFFDAY,
    CONF_EL_TARIFF,
    CONF_EL_PRICE_ENTITY,
    CONF_FROST,
    CONF_GAS_BY_POWER,
    CONF_GAS_KWH_PER_M3,
    CONF_GAS_METER,
    CONF_GAS_PRICE,
    CONF_GAS_PRICE_ENTITY,
    CONF_GAS_RATE,
    CONF_HOUSE_HUMIDITY,
    CONF_HOUSE_SENSOR,
    CONF_MOULD,
    CONF_MOULD_HOURS,
    CONF_MOULD_RH,
    CONF_MOULD_TEMP,
    CONF_MOULD_COLD,
    CONF_HUMIDITY_WATCH,
    DEFAULT_MOULD_COLD,
    CONF_HYBRID_MODE,
    CONF_BOILER_WHILE_AC,
    CONF_VALVE_CEILING,
    CONF_AC_START_BELOW,
    CONF_AC_STOP_ABOVE,
    CONF_AC_ONCE,
    CONF_METER_REMINDER,
    CONF_NIGHT_TEMP,
    CONF_MORNING_TEMP,
    CONF_MORNING_START,
    CONF_MORNING_END,
    DEFAULT_MORNING_START,
    DEFAULT_MORNING_END,
    CONF_NIGHT_START,
    CONF_NIGHT_END,
    DEFAULT_NIGHT_START,
    DEFAULT_NIGHT_END,
    DEFAULT_METER_REMINDER,
    DEFAULT_AC_START_BELOW,
    DEFAULT_AC_STOP_ABOVE,
    CONF_OUTDOOR_HUMIDITY,
    CONF_VENTILATE,
    CONF_LANGUAGE,
    CONF_NAME,
    CONF_NOTIFY,
    CONF_NOTIFY_WINDOW_TARGETS,
    CONF_NOTIFY_OFFLINE,
    CONF_NOTIFY_BATTERY,
    CONF_ZONE_TRV_CALIBRATE,
    CONF_ZONE_TRV_EXERCISE,
    CONF_ZONE_ELECTRIC,
    CONF_ZONE_HEATER_POWER,
    CONF_ZONE_HEATER_WATTS,
    CONF_NOTIFY_WINDOW,
    CONF_OUTDOOR,
    CONF_WEATHER,
    CONF_FORECAST_HOURS,
    CONF_LONG_AWAY_HOURS,
    CONF_LONG_AWAY_TEMP,
    DEFAULT_FORECAST_HOURS,
    DEFAULT_LONG_AWAY_HOURS,
    DEFAULT_LONG_AWAY_TEMP,
    CONF_OVERRIDE_MINUTES,
    CONF_PERSONS,
    CONF_PREHEAT,
    CONF_PREHEAT_MAX,
    CONF_COAST,
    CONF_COAST_MARGIN,
    CONF_COAST_MAX,
    CONF_SCHEDULE,
    CONF_SCHEDULE_OFFDAY,
    CONF_WORKDAY,
    CONF_NEARBY_KM,
    DEFAULT_NEARBY_KM,
    CONF_SPLIT_HOT_WATER,
    CONF_WARM_OFF,
    CONF_WEEKLY_REPORT,
    CONF_MONTHLY_REPORT,
    CONF_WINDOW_DETECT,
    CONF_WINDOW_DROP,
    CONF_WINDOW_DROP_MINUTES,
    CONF_WINDOW_HOLD,
    CONF_WINDOWS,
    CONF_ZONE_AC_POWER,
    CONF_ZONE_ACS,
    CONF_ZONE_FOLLOW_BOILER,
    CONF_ZONE_ID,
    CONF_ZONE_NAME,
    CONF_ZONE_HUMIDITY,
    CONF_ZONE_SENSOR,
    CONF_ZONE_TRVS,
    CONF_ZONES,
    DEFAULT_AC_MIN_OUTDOOR,
    DEFAULT_AC_OFFSET,
    DEFAULT_AC_THRESHOLD,
    DEFAULT_ARRIVAL_KM,
    DEFAULT_AWAY,
    DEFAULT_AWAY_DELAY,
    DEFAULT_BURNER_THRESHOLD,
    DEFAULT_COMFORT,
    DEFAULT_ECO,
    DEFAULT_FROST,
    DEFAULT_GAS_KWH_PER_M3,
    DEFAULT_OVERRIDE_MINUTES,
    DEFAULT_MOULD_HOURS,
    DEFAULT_MOULD_RH,
    DEFAULT_MOULD_TEMP,
    DEFAULT_PREHEAT_MAX,
    DEFAULT_COAST_MARGIN,
    DEFAULT_COAST_MAX,
    DEFAULT_WINDOW_DROP,
    DEFAULT_WINDOW_DROP_MINUTES,
    DEFAULT_WINDOW_HOLD,
    DOMAIN,
    LANG_AUTO,
    LANGUAGES,
)
from .controller import effective_config
from .smart import parse_tariff
from .equipment import (
    BOILER_CONDENSING,
    BOILER_CONVENTIONAL,
    BOILER_UNKNOWN,
    SCOP_BY_CLASS,
)
from .units import (
    CELSIUS,
    from_celsius,
    ha_unit,
    interval_from_celsius,
    interval_to_celsius,
    is_celsius,
    to_celsius,
)

# Settings are stored in °C and shown in the unit set in Home Assistant.
TEMP_KEYS = (
    CONF_FALLBACK_TEMP,
    CONF_COMFORT,
    CONF_ECO,
    CONF_AWAY,
    CONF_FROST,
    CONF_WARM_OFF,
    CONF_LONG_AWAY_TEMP,
    CONF_NIGHT_TEMP,
    CONF_MORNING_TEMP,
    CONF_VALVE_CEILING,
    CONF_AC_THRESHOLD,
    CONF_AC_MIN_OUTDOOR,
    CONF_BOILER_WHILE_AC,
    CONF_MOULD_TEMP,
    CONF_MOULD_COLD,
)
# temperature differences: converted without the 32 °F offset
INTERVAL_KEYS = (
    CONF_WINDOW_DROP, CONF_AC_OFFSET, CONF_AC_START_BELOW, CONF_AC_STOP_ABOVE, CONF_COAST_MARGIN
)


def _temp(min_c: float = 5, max_c: float = 30, unit: str = CELSIUS) -> selector.NumberSelector:
    """A temperature field: the range is given in °C and shown in ``unit``."""
    if is_celsius(unit):
        return _number(min_c, max_c, 0.5)
    low = math.floor(from_celsius(min_c, unit))
    high = math.ceil(from_celsius(max_c, unit))
    return _number(low, high, 0.1)


def _interval(min_c: float, max_c: float, step_c: float, unit: str = CELSIUS) -> selector.NumberSelector:
    """A temperature difference field: the range is given in °C and shown in ``unit``."""
    if is_celsius(unit):
        return _number(min_c, max_c, step_c)
    low = round(interval_from_celsius(min_c, unit), 1)
    high = round(interval_from_celsius(max_c, unit), 1)
    return _number(low, high, 0.1)


def _default_temp(celsius: float, unit: str) -> float:
    """A default level in ``unit``: whole degrees outside °C (21 °C shows as 70 °F)."""
    return celsius if is_celsius(unit) else float(round(from_celsius(celsius, unit)))


def _default_interval(celsius: float, unit: str) -> float:
    return celsius if is_celsius(unit) else round(interval_from_celsius(celsius, unit), 1)


def shown(values: dict[str, Any], unit: str) -> dict[str, Any]:
    """Stored settings (°C) as the forms show them."""
    if is_celsius(unit):
        return dict(values)
    out = dict(values)
    for key in TEMP_KEYS:
        if isinstance(out.get(key), int | float) and not isinstance(out[key], bool):
            out[key] = round(from_celsius(float(out[key]), unit), 1)
    for key in INTERVAL_KEYS:
        if isinstance(out.get(key), int | float) and not isinstance(out[key], bool):
            out[key] = round(interval_from_celsius(float(out[key]), unit), 1)
    return out


def stored(values: dict[str, Any], unit: str) -> dict[str, Any]:
    """Form input in ``unit`` as stored (°C)."""
    if is_celsius(unit):
        return dict(values)
    out = dict(values)
    for key in TEMP_KEYS:
        if isinstance(out.get(key), int | float) and not isinstance(out[key], bool):
            out[key] = round(to_celsius(float(out[key]), unit), 2)
    for key in INTERVAL_KEYS:
        if isinstance(out.get(key), int | float) and not isinstance(out[key], bool):
            out[key] = round(interval_to_celsius(float(out[key]), unit), 2)
    return out


def _number(min_v: float, max_v: float, step: float | str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=min_v, max=max_v, step=step, mode=selector.NumberSelectorMode.BOX)
    )


CLIMATE = selector.EntitySelector(selector.EntitySelectorConfig(domain="climate"))
CLIMATES = selector.EntitySelector(selector.EntitySelectorConfig(domain="climate", multiple=True))
TEMP_SENSOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="temperature")
)
HUMIDITY = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="humidity")
)
HUMIDITY_MANY = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="humidity", multiple=True)
)
OUTDOOR = selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor", "weather"]))
WEATHER = selector.EntitySelector(selector.EntitySelectorConfig(domain="weather"))
WORKDAY = selector.EntitySelector(selector.EntitySelectorConfig(domain="binary_sensor"))
PERSONS = selector.EntitySelector(selector.EntitySelectorConfig(domain="person", multiple=True))
SCHEDULE = selector.EntitySelector(
    selector.EntitySelectorConfig(domain=["schedule", "input_boolean", "binary_sensor"])
)
WINDOWS = selector.EntitySelector(selector.EntitySelectorConfig(domain="binary_sensor", multiple=True))
SENSOR = selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor", "input_number"]))
POWER = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="power"))
POWER_MULTI = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="power", multiple=True)
)
DISTANCES = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor", device_class="distance", multiple=True)
)
GAS_METER = selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor", "input_number"]))
BINARY = selector.EntitySelector(selector.EntitySelectorConfig(domain="binary_sensor"))
PLAIN_SENSOR = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))


def _opt(key: str, values: dict[str, Any], default: Any = None) -> vol.Optional:
    """Optional field pre-filled with the current value (clearable)."""
    if key in values and values[key] not in (None, "", []):
        return vol.Optional(key, description={"suggested_value": values[key]})
    if default is not None:
        return vol.Optional(key, description={"suggested_value": default})
    return vol.Optional(key)


def _req(key: str, values: dict[str, Any], default: Any) -> vol.Required:
    return vol.Required(key, default=values.get(key, default))


def house_schema(values: dict[str, Any], with_name: bool, unit: str = CELSIUS) -> vol.Schema:
    """``values`` as shown: in ``unit``."""
    fields: dict[Any, Any] = {}
    if with_name:
        fields[_req(CONF_NAME, values, "Home")] = selector.TextSelector()
    fields.update(
        {
            _opt(CONF_BOILER, values): CLIMATE,
            _req(CONF_FALLBACK, values, FALLBACK_KEEP): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[FALLBACK_KEEP, FALLBACK_TEMP, FALLBACK_PRESET], translation_key="fallback_mode"
                )
            ),
            _opt(CONF_FALLBACK_TEMP, values): _temp(5, 25, unit),
            _opt(CONF_FALLBACK_PRESET, values): selector.TextSelector(),
            vol.Required(CONF_FALLBACK_ON_STOP, default=values.get(CONF_FALLBACK_ON_STOP, False)): selector.BooleanSelector(),
            _opt(CONF_HOUSE_SENSOR, values): TEMP_SENSOR,
            _opt(CONF_HOUSE_HUMIDITY, values): HUMIDITY,
            _opt(CONF_OUTDOOR, values): OUTDOOR,
            _opt(CONF_WEATHER, values): WEATHER,
            _opt(CONF_OUTDOOR_HUMIDITY, values): HUMIDITY,
            _opt(CONF_PERSONS, values): PERSONS,
            _opt(CONF_SCHEDULE, values): SCHEDULE,
            _opt(CONF_WORKDAY, values): WORKDAY,
            _opt(CONF_SCHEDULE_OFFDAY, values): SCHEDULE,
            _opt(CONF_WINDOWS, values): WINDOWS,
            _req(CONF_COMFORT, values, _default_temp(DEFAULT_COMFORT, unit)): _temp(unit=unit),
            _req(CONF_ECO, values, _default_temp(DEFAULT_ECO, unit)): _temp(unit=unit),
            _req(CONF_AWAY, values, _default_temp(DEFAULT_AWAY, unit)): _temp(unit=unit),
            _req(CONF_FROST, values, _default_temp(DEFAULT_FROST, unit)): _temp(3, 12, unit),
        }
    )
    if not with_name:
        fields.update(
            {
                _opt(CONF_WARM_OFF, values): _temp(10, 30, unit),
                _req(CONF_AWAY_DELAY, values, DEFAULT_AWAY_DELAY): _number(0, 240, 1),
                _req(CONF_LONG_AWAY_HOURS, values, DEFAULT_LONG_AWAY_HOURS): _number(0, 720, 1),
                _req(CONF_LONG_AWAY_TEMP, values, _default_temp(DEFAULT_LONG_AWAY_TEMP, unit)): _temp(5, 20, unit),
                _opt(CONF_NIGHT_TEMP, values): _temp(5, 25, unit),
                _req(CONF_NIGHT_START, values, DEFAULT_NIGHT_START): selector.TimeSelector(),
                _req(CONF_NIGHT_END, values, DEFAULT_NIGHT_END): selector.TimeSelector(),
                _opt(CONF_MORNING_TEMP, values): _temp(5, 25, unit),
                _req(CONF_MORNING_START, values, DEFAULT_MORNING_START): selector.TimeSelector(),
                _req(CONF_MORNING_END, values, DEFAULT_MORNING_END): selector.TimeSelector(),
                _opt(CONF_VALVE_CEILING, values): _temp(5, 30, unit),
                _req(CONF_OVERRIDE_MINUTES, values, DEFAULT_OVERRIDE_MINUTES): _number(10, 1440, 5),
                vol.Required(
                    CONF_WINDOW_DETECT, default=values.get(CONF_WINDOW_DETECT, True)
                ): selector.BooleanSelector(),
                _req(CONF_WINDOW_DROP, values, _default_interval(DEFAULT_WINDOW_DROP, unit)): _interval(
                    0.3, 3, 0.1, unit
                ),
                _req(CONF_WINDOW_DROP_MINUTES, values, DEFAULT_WINDOW_DROP_MINUTES): _number(2, 30, 1),
                _req(CONF_WINDOW_HOLD, values, DEFAULT_WINDOW_HOLD): _number(5, 120, 5),
            }
        )
    fields[_req(CONF_LANGUAGE, values, LANG_AUTO)] = selector.SelectSelector(
        selector.SelectSelectorConfig(options=list(LANGUAGES), translation_key="language")
    )
    return vol.Schema(fields)


def hybrid_schema(values: dict[str, Any], unit: str = CELSIUS) -> vol.Schema:
    return vol.Schema(
        {
            _req(CONF_HYBRID_MODE, values, engine.HYBRID_AUTO): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[engine.HYBRID_AUTO, engine.HYBRID_BOILER, engine.HYBRID_AC],
                    translation_key="hybrid_mode",
                )
            ),
            _req(CONF_AC_THRESHOLD, values, _default_temp(DEFAULT_AC_THRESHOLD, unit)): _temp(-20, 25, unit),
            _req(CONF_AC_MIN_OUTDOOR, values, _default_temp(DEFAULT_AC_MIN_OUTDOOR, unit)): _temp(-30, 10, unit),
            _req(CONF_AC_OFFSET, values, _default_interval(DEFAULT_AC_OFFSET, unit)): _interval(0, 6, 0.5, unit),
            _opt(CONF_BOILER_WHILE_AC, values): _temp(5, 25, unit),
            _req(CONF_AC_START_BELOW, values, _default_interval(DEFAULT_AC_START_BELOW, unit)): _interval(
                0.2, 3, 0.1, unit
            ),
            _req(CONF_AC_STOP_ABOVE, values, _default_interval(DEFAULT_AC_STOP_ABOVE, unit)): _interval(
                0, 2, 0.1, unit
            ),
            vol.Required(CONF_AC_ONCE, default=values.get(CONF_AC_ONCE, False)): selector.BooleanSelector(),
            _opt(CONF_GAS_PRICE_ENTITY, values): SENSOR,
            _opt(CONF_GAS_PRICE, values): _number(0, 100, "any"),
            _opt(CONF_EL_PRICE_ENTITY, values): SENSOR,
            _opt(CONF_EL_PRICE, values): _number(0, 100, "any"),
            _opt(CONF_EL_TARIFF, values): selector.TextSelector(selector.TextSelectorConfig(multiline=True)),
            _opt(CONF_EL_PRICE_OFFDAY, values): _number(0, 100, "any"),
        }
    )


def power_schema(values: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            _opt(CONF_BOILER_POWER, values): POWER,
            _req(CONF_BURNER_THRESHOLD, values, DEFAULT_BURNER_THRESHOLD): _number(1, 2000, 1),
            _opt(CONF_FLAME_SENSOR, values): BINARY,
            _opt(CONF_MODULATION_SENSOR, values): PLAIN_SENSOR,
            _opt(CONF_HOT_WATER_SENSOR, values): BINARY,
            vol.Required(
                CONF_BURNER_FROM_THERMOSTAT, default=values.get(CONF_BURNER_FROM_THERMOSTAT, False)
            ): selector.BooleanSelector(),
            _opt(CONF_GAS_METER, values): GAS_METER,
            _opt(CONF_GAS_RATE, values): _number(0.2, 6, 0.01),
            _req(CONF_GAS_KWH_PER_M3, values, DEFAULT_GAS_KWH_PER_M3): _number(8, 12, 0.01),
            vol.Required(
                CONF_GAS_BY_POWER, default=values.get(CONF_GAS_BY_POWER, True)
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_SPLIT_HOT_WATER, default=values.get(CONF_SPLIT_HOT_WATER, True)
            ): selector.BooleanSelector(),
        }
    )


def equipment_schema(values: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            _opt(CONF_BOILER_MODEL, values): selector.TextSelector(),
            _req(CONF_BOILER_TYPE, values, BOILER_UNKNOWN): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[BOILER_CONDENSING, BOILER_CONVENTIONAL, BOILER_UNKNOWN],
                    translation_key="boiler_type",
                )
            ),
            _opt(CONF_BOILER_POWER_KW, values): _number(1, 100, 0.1),
            _opt(CONF_BOILER_EFFICIENCY_PCT, values): _number(60, 115, 0.1),
            _opt(CONF_AC_MODEL, values): selector.TextSelector(),
            _opt(CONF_AC_HEAT_W, values): _number(300, 30000, 1),
            _opt(CONF_AC_INPUT_W, values): _number(100, 10000, 1),
            _req(CONF_AC_ENERGY_CLASS, values, "unknown"): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[*SCOP_BY_CLASS, "unknown"],
                    translation_key="ac_energy_class",
                )
            ),
        }
    )


def smart_schema(values: dict[str, Any], unit: str = CELSIUS) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_PREHEAT, default=values.get(CONF_PREHEAT, True)): selector.BooleanSelector(),
            _req(CONF_PREHEAT_MAX, values, DEFAULT_PREHEAT_MAX): _number(15, 360, 5),
            vol.Required(CONF_COAST, default=values.get(CONF_COAST, True)): selector.BooleanSelector(),
            _req(CONF_COAST_MAX, values, DEFAULT_COAST_MAX): _number(10, 180, 5),
            _req(CONF_COAST_MARGIN, values, _default_interval(DEFAULT_COAST_MARGIN, unit)): _interval(0.1, 2, 0.1, unit),
            _req(CONF_FORECAST_HOURS, values, DEFAULT_FORECAST_HOURS): _number(0, 12, 1),
            _opt(CONF_ARRIVAL_SENSORS, values): DISTANCES,
            _req(CONF_ARRIVAL_KM, values, DEFAULT_ARRIVAL_KM): _number(1, 200, 0.5),
            _req(CONF_NEARBY_KM, values, DEFAULT_NEARBY_KM): _number(0, 100, 0.5),
            vol.Required(CONF_MOULD, default=values.get(CONF_MOULD, True)): selector.BooleanSelector(),
            _req(CONF_MOULD_RH, values, DEFAULT_MOULD_RH): _number(50, 90, 1),
            _req(CONF_MOULD_HOURS, values, DEFAULT_MOULD_HOURS): _number(0.5, 24, 0.5),
            _req(CONF_MOULD_TEMP, values, _default_temp(DEFAULT_MOULD_TEMP, unit)): _temp(12, 24, unit),
            _req(CONF_MOULD_COLD, values, _default_temp(DEFAULT_MOULD_COLD, unit)): _temp(10, 20, unit),
            _opt(CONF_HUMIDITY_WATCH, values): HUMIDITY_MANY,
            vol.Required(CONF_VENTILATE, default=values.get(CONF_VENTILATE, True)): selector.BooleanSelector(),
        }
    )


def notify_schema(values: dict[str, Any], services: list[str]) -> vol.Schema:
    options = sorted(
        set(services) | set(values.get(CONF_NOTIFY, [])) | set(values.get(CONF_NOTIFY_WINDOW_TARGETS, []))
    )
    targets = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options, multiple=True, custom_value=True,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )
    return vol.Schema(
        {
            _opt(CONF_NOTIFY, values): targets,
            _opt(CONF_NOTIFY_WINDOW_TARGETS, values): targets,
            vol.Required(CONF_NOTIFY_WINDOW, default=values.get(CONF_NOTIFY_WINDOW, True)): selector.BooleanSelector(),
            vol.Required(CONF_NOTIFY_OFFLINE, default=values.get(CONF_NOTIFY_OFFLINE, True)): selector.BooleanSelector(),
            vol.Required(CONF_NOTIFY_BATTERY, default=values.get(CONF_NOTIFY_BATTERY, True)): selector.BooleanSelector(),
            vol.Required(CONF_WEEKLY_REPORT, default=values.get(CONF_WEEKLY_REPORT, True)): selector.BooleanSelector(),
            vol.Required(CONF_MONTHLY_REPORT, default=values.get(CONF_MONTHLY_REPORT, True)): selector.BooleanSelector(),
            _req(CONF_METER_REMINDER, values, DEFAULT_METER_REMINDER): _number(0, 90, 1),
        }
    )


def zone_schema(values: dict[str, Any], unit: str = CELSIUS) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_ZONE_NAME, default=values.get(CONF_ZONE_NAME, "")): selector.TextSelector(),
            _opt(CONF_ZONE_SENSOR, values): TEMP_SENSOR,
            _opt(CONF_ZONE_HUMIDITY, values): HUMIDITY,
            _opt(CONF_ZONE_TRVS, values): CLIMATES,
            _opt(CONF_ZONE_ACS, values): CLIMATES,
            _opt(CONF_ZONE_AC_POWER, values): POWER_MULTI,
            vol.Required(
                CONF_ZONE_ELECTRIC, default=values.get(CONF_ZONE_ELECTRIC, False)
            ): selector.BooleanSelector(),
            _opt(CONF_ZONE_HEATER_POWER, values): POWER_MULTI,
            _opt(CONF_ZONE_HEATER_WATTS, values): _number(100, 5000, 50),
            _opt(CONF_WINDOWS, values): WINDOWS,
            _opt(CONF_SCHEDULE, values): SCHEDULE,
            _opt(CONF_SCHEDULE_OFFDAY, values): SCHEDULE,
            _opt(CONF_PERSONS, values): PERSONS,
            _opt(CONF_ARRIVAL_SENSORS, values): DISTANCES,
            _opt(CONF_COMFORT, values): _temp(unit=unit),
            _opt(CONF_ECO, values): _temp(unit=unit),
            _opt(CONF_AWAY, values): _temp(unit=unit),
            vol.Required(
                CONF_ZONE_FOLLOW_BOILER, default=values.get(CONF_ZONE_FOLLOW_BOILER, False)
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_ZONE_TRV_CALIBRATE, default=values.get(CONF_ZONE_TRV_CALIBRATE, True)
            ): selector.BooleanSelector(),
            vol.Required(
                CONF_ZONE_TRV_EXERCISE, default=values.get(CONF_ZONE_TRV_EXERCISE, True)
            ): selector.BooleanSelector(),
        }
    )


def _merge(current: dict[str, Any], schema: vol.Schema, user_input: dict[str, Any]) -> dict[str, Any]:
    """Apply a form: keys of the form missing from the input were cleared."""
    result = dict(current)
    for marker in schema.schema:
        key = str(marker)
        if key in user_input and (user_input[key] is False or user_input[key] not in (None, "", [])):
            result[key] = user_input[key]
        else:
            result.pop(key, None)
    return result


class HeatWiseConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a HeatWise house."""

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        unit = ha_unit(self.hass)
        schema = house_schema(user_input or {}, with_name=True, unit=unit)
        if user_input is not None:
            self._data = _merge({}, schema, stored(user_input, unit))
            return await self.async_step_equipment()
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_equipment(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Boiler and AC from the datasheet; everything may stay empty."""
        schema = equipment_schema(self._data)
        if user_input is not None:
            data = _merge(self._data, schema, user_input)
            return self.async_create_entry(title=data[CONF_NAME], data=data)
        return self.async_show_form(step_id="equipment", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HeatWiseOptionsFlow()


class HeatWiseOptionsFlow(OptionsFlow):
    """Change the house, the hybrid rules and the zones."""

    def __init__(self) -> None:
        self._zone_id: str | None = None

    @property
    def _values(self) -> dict[str, Any]:
        return effective_config(self.config_entry)

    @property
    def _unit(self) -> str:
        return ha_unit(self.hass)

    def _apply(self, schema: vol.Schema, user_input: dict[str, Any]) -> ConfigFlowResult:
        return self._save(_merge(self._values, schema, stored(user_input, self._unit)))

    def _save(self, values: dict[str, Any]) -> ConfigFlowResult:
        values = dict(values)
        values.pop(CONF_NAME, None)
        return self.async_create_entry(data=values)

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        menu = ["house", "equipment", "hybrid", "power", "smart", "notify", "add_zone"]
        if self._values.get(CONF_ZONES):
            menu += ["edit_zone", "remove_zone"]
        return self.async_show_menu(step_id="init", menu_options=menu)

    async def async_step_house(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = house_schema(shown(self._values, self._unit), with_name=False, unit=self._unit)
        if user_input is not None:
            return self._apply(schema, user_input)
        return self.async_show_form(step_id="house", data_schema=schema)

    async def async_step_equipment(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = equipment_schema(self._values)
        if user_input is not None:
            return self._save(_merge(self._values, schema, user_input))
        return self.async_show_form(step_id="equipment", data_schema=schema)

    async def async_step_hybrid(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = hybrid_schema(shown(self._values, self._unit), self._unit)
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                parse_tariff(user_input.get(CONF_EL_TARIFF))
            except ValueError:
                errors[CONF_EL_TARIFF] = "invalid_tariff"
            else:
                return self._apply(schema, user_input)
            schema = hybrid_schema(user_input, self._unit)
        return self.async_show_form(step_id="hybrid", data_schema=schema, errors=errors)

    async def async_step_power(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = power_schema(self._values)
        if user_input is not None:
            return self._save(_merge(self._values, schema, user_input))
        return self.async_show_form(step_id="power", data_schema=schema)

    async def async_step_smart(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        schema = smart_schema(shown(self._values, self._unit), self._unit)
        if user_input is not None:
            return self._apply(schema, user_input)
        return self.async_show_form(step_id="smart", data_schema=schema)

    async def async_step_notify(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        services = [f"notify.{name}" for name in self.hass.services.async_services().get("notify", {})]
        schema = notify_schema(self._values, services)
        if user_input is not None:
            return self._save(_merge(self._values, schema, user_input))
        return self.async_show_form(step_id="notify", data_schema=schema)

    def _zones(self) -> list[dict[str, Any]]:
        return [dict(z) for z in self._values.get(CONF_ZONES, [])]

    async def _zone_form(
        self, step_id: str, current: dict[str, Any], user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        schema = zone_schema(user_input or shown(current, self._unit), self._unit)
        errors: dict[str, str] = {}
        if user_input is not None:
            zone = _merge(
                {CONF_ZONE_ID: current.get(CONF_ZONE_ID) or uuid.uuid4().hex[:8]},
                schema,
                stored(user_input, self._unit),
            )
            if not zone.get(CONF_ZONE_TRVS) and not zone.get(CONF_ZONE_ACS):
                errors["base"] = "zone_needs_device"
            else:
                zones = [z for z in self._zones() if z[CONF_ZONE_ID] != zone[CONF_ZONE_ID]]
                zones.append(zone)
                return self._save({**self._values, CONF_ZONES: zones})
        return self.async_show_form(step_id=step_id, data_schema=schema, errors=errors)

    async def async_step_add_zone(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._zone_form("add_zone", {}, user_input)

    def _zone_picker(self) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(CONF_ZONE_ID): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=z[CONF_ZONE_ID], label=z[CONF_ZONE_NAME])
                            for z in self._zones()
                        ]
                    )
                )
            }
        )

    async def async_step_edit_zone(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._zone_id = user_input[CONF_ZONE_ID]
            return await self.async_step_zone()
        return self.async_show_form(step_id="edit_zone", data_schema=self._zone_picker())

    async def async_step_zone(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        current = next((z for z in self._zones() if z[CONF_ZONE_ID] == self._zone_id), {})
        return await self._zone_form("zone", current, user_input)

    async def async_step_remove_zone(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            zones = [z for z in self._zones() if z[CONF_ZONE_ID] != user_input[CONF_ZONE_ID]]
            return self._save({**self._values, CONF_ZONES: zones})
        return self.async_show_form(step_id="remove_zone", data_schema=self._zone_picker())
