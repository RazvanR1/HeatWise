"""HeatWise controller: reads Home Assistant, runs the engine, drives devices."""

from __future__ import annotations

import asyncio

import logging
import math
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_TEMPERATURE,
    EVENT_HOMEASSISTANT_STOP,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import engine
from .const import (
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
    HDD_BASE,
    DEFAULT_AC_START_BELOW,
    DEFAULT_AC_STOP_ABOVE,
    CONF_OUTDOOR_HUMIDITY,
    CONF_VENTILATE,
    STARTUP_GRACE_SECONDS,
    VENT_COOLDOWN_HOURS,
    VENT_HOURS,
    VENT_MIN_DIFF,
    VENT_MIN_RH,
    AC_NO_START_MINUTES,
    AC_POWER_MAX_GAP_SECONDS,
    CONF_AC_MIN_OUTDOOR,
    CONF_AC_OFFSET,
    CONF_AC_THRESHOLD,
    CONF_ARRIVAL_KM,
    CONF_ARRIVAL_SENSORS,
    CONF_AWAY,
    CONF_AWAY_DELAY,
    CONF_BOILER,
    CONF_BOILER_POWER,
    CONF_BURNER_THRESHOLD,
    CONF_FLAME_SENSOR,
    CONF_MODULATION_SENSOR,
    CONF_HOT_WATER_SENSOR,
    CONF_BURNER_FROM_THERMOSTAT,
    BURNER_PLUG,
    BURNER_FLAME,
    BURNER_THERMOSTAT,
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
    TOTAL_METRICS,
    CONF_EL_PRICE_ENTITY,
    CONF_FROST,
    CONF_GAS_BY_POWER,
    CONF_GAS_KWH_PER_M3,
    CONF_GAS_METER,
    CONF_GAS_PRICE,
    CONF_GAS_PRICE_ENTITY,
    CONF_HOUSE_HUMIDITY,
    CONF_HOUSE_SENSOR,
    CONF_MOULD,
    CONF_MOULD_HOURS,
    CONF_MOULD_RH,
    CONF_MOULD_TEMP,
    CONF_MOULD_COLD,
    CONF_HUMIDITY_WATCH,
    DEFAULT_MOULD_COLD,
    WATCH_PREFIX,
    CONF_HYBRID_MODE,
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
    ELECTRIC_PLATFORMS,
    DELIVERY_ATTEMPTS,
    DELIVERY_MINUTES,
    EXERCISE_MINUTES,
    CONF_NOTIFY_WINDOW,
    CONF_OUTDOOR,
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
    CONF_WEATHER,
    CONF_FORECAST_HOURS,
    CONF_LONG_AWAY_HOURS,
    CONF_LONG_AWAY_TEMP,
    DEFAULT_FORECAST_HOURS,
    DEFAULT_LONG_AWAY_HOURS,
    DEFAULT_LONG_AWAY_TEMP,
    FORECAST_REFRESH_MINUTES,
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
    DEBOUNCE_SECONDS,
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
    DEFAULT_HEAT_RATE,
    DEFAULT_MOULD_HOURS,
    DEFAULT_MOULD_RH,
    DEFAULT_MOULD_TEMP,
    DEFAULT_OVERRIDE_MINUTES,
    DEFAULT_PREHEAT_MAX,
    DEFAULT_COAST_MARGIN,
    DEFAULT_COAST_MAX,
    COOL_COMFORT_SLACK,
    COOL_MAX_HOURS,
    DEFAULT_WINDOW_DROP,
    DEFAULT_WINDOW_DROP_MINUTES,
    DEFAULT_WINDOW_HOLD,
    DOMAIN,
    EVAL_INTERVAL_SECONDS,
    HEAT_SESSION_MAX_HOURS,
    LAG_RISE,
    HOT_WATER_GRACE_SECONDS,
    HOUSE_ZONE_ID,
    LANG_AUTO,
    METER_SOURCE_MANUAL,
    METER_SOURCE_SENSOR,
    OFFLINE_MINUTES,
    OWN_COMMAND_GRACE_SECONDS,
    REPORT_HOUR,
    REPORT_WEEKDAY,
    SIGNAL_UPDATE,
    STORAGE_VERSION,
    STORED_PERIODS,
    WINDOW_DELAY_SECONDS,
)
from .burner import (
    learned_rate,
    meter_reading_action,
    power_weight,
    split_hot_water,
    update_power_ref,
)
from .devices import Delivery, battery_low, delivery_failed, exercise_due, track_delivery, trv_offset
from .equipment import Equipment
from .equipment import resolve as resolve_equipment
from .runlog import AC_PREFIX, DEVICE_BOILER, add_slice, run_kind
from .smart import (
    ArrivalWatcher,
    WindowDetector,
    distance_sensor_for,
    person_status,
    add_sample,
    forecast_at,
    forecast_window,
    learn_rate,
    coast_due,
    cool_rate,
    parse_forecast,
    rate_for,
    airing_advice,
    damp_reason,
    dew_point,
    notify_text,
    parse_tariff,
    rooms_to_air,
    tariff_next_change,
    tariff_price,
    weekly_report,
    month_name,
    monthly_report,
)
from .thermal import (
    HeatSession,
    RoomModel,
    adjust_factor,
    learn_gain,
    learn_lag,
    linear_minutes,
    mean_outdoor,
    warmup_minutes,
)
from .units import from_celsius, ha_unit, to_celsius, unit_symbol

_LOGGER = logging.getLogger(__name__)

HEAT_ACTIONS = ("heating", "preheating")
BURNER_BOOK_SECONDS = 300


class MeterReadingError(ValueError):
    """A gas meter index typed in by hand that HeatWise cannot use."""

    def __init__(self, key: str, **placeholders: Any) -> None:
        super().__init__(key)
        self.key = key
        self.placeholders = placeholders

BOOST_MINUTES = 60
SCHEDULE_PRESETS = ("program", "schedule", "auto", "Program", "Schedule", "Auto")


def _float(state: State | None, attribute: str | None = None) -> float | None:
    if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        return None
    raw = state.attributes.get(attribute) if attribute else state.state
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def _temp(hass: HomeAssistant, state: State | None, attribute: str | None = None) -> float | None:
    """A temperature reading in °C, whatever unit it is shown in."""
    value = _float(state, attribute)
    if value is None:
        return None
    if attribute is None:
        unit = state.attributes.get("unit_of_measurement")
    elif attribute == "temperature" and state.domain == "weather":
        unit = state.attributes.get("temperature_unit")
    else:
        unit = None  # climate attributes are shown in the unit set in Home Assistant
    return to_celsius(value, unit or ha_unit(hass))


def effective_config(entry: ConfigEntry) -> dict[str, Any]:
    """Options hold the full settings once saved; the name stays in data."""
    if entry.options:
        return {CONF_NAME: entry.data.get(CONF_NAME, entry.title), **entry.options}
    return dict(entry.data)


async def apply_fallback(hass: HomeAssistant, config: dict[str, Any], remember=None) -> None:
    """Set the main thermostat to what the user chose for when HeatWise is not in charge."""
    mode = config.get(CONF_FALLBACK, FALLBACK_KEEP)
    boiler = config.get(CONF_BOILER)
    state = hass.states.get(boiler) if boiler else None
    if mode == FALLBACK_KEEP or state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        return
    try:
        async with asyncio.timeout(10):
            if mode == FALLBACK_TEMP and config.get(CONF_FALLBACK_TEMP) is not None:
                await hass.services.async_call(
                    "climate", "set_temperature",
                    {
                        ATTR_ENTITY_ID: boiler,
                        ATTR_TEMPERATURE: round(from_celsius(float(config[CONF_FALLBACK_TEMP]), ha_unit(hass)), 1),
                    },
                    blocking=True,
                )
            elif mode == FALLBACK_PRESET and config.get(CONF_FALLBACK_PRESET):
                preset = config[CONF_FALLBACK_PRESET]
                if preset in (state.attributes.get("preset_modes") or []):
                    if remember is not None:
                        remember(state.attributes.get("preset_mode"))
                    await hass.services.async_call(
                        "climate", "set_preset_mode", {ATTR_ENTITY_ID: boiler, "preset_mode": preset}, blocking=True
                    )
    except Exception as err:  # noqa: BLE001 - shutting down: do what can be done
        _LOGGER.warning("HeatWise could not set the fallback on %s: %s", boiler, err)


class HeatWiseController:
    """One controller per HeatWise house (config entry)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.store: Store = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self.plan: engine.Plan | None = None
        self.zone_states: dict[str, engine.ZoneState] = {}
        self.control_enabled = True
        self.use_ac = True
        self.presets: dict[str, tuple[str, str | None]] = {}
        self.enabled: dict[str, bool] = {}
        self.overrides: dict[str, tuple[float, str]] = {}
        self.ac_owned: set[str] = set()
        self.ac_blocked: dict[str, str] = {}
        self.previous_source = engine.SOURCE_BOILER
        self.previous_warm_off = False
        self.burner_day = dt_util.now().date().isoformat()
        self.burner_seconds = 0.0
        self.burner_on_since: datetime | None = None
        self.burner_total_seconds = 0.0
        self.burner_load_seconds = 0.0
        self.burner_power: float | None = None
        self.power_ref: float | None = None
        self.heat_demand: bool | None = None
        self._demand_off_at: datetime | None = None
        self._hot_water_on = False
        self._fallback_preset_before: str | None = None  # thermostat preset to restore on return
        self._restore_notified = False  # told the user the preset could not be restored
        self.gas_total_m3 = 0.0
        # running totals that never reset, for the Energy dashboard and long-term statistics
        self.totals: dict[str, float] = dict.fromkeys(TOTAL_METRICS, 0.0)
        self.period_keys: dict[str, str] = self._current_period_keys()
        self.period_values: dict[str, dict[str, float]] = {
            p: self._empty_period() for p in STORED_PERIODS
        }
        self.last_week: dict[str, float] | None = None
        # the month that ended and the one before it, with their "YYYY-MM" keys
        self.last_month: dict[str, float] | None = None
        self.last_month_key: str | None = None
        self.prev_month: dict[str, float] | None = None
        self.prev_month_key: str | None = None
        self._month_reported: str | None = None
        self.heat_rates: dict[str, float] = {}
        self.heat_samples: dict[str, list[list[float]]] = {}
        self.forecast: list[tuple[datetime, float]] = []
        self._forecast_at: datetime | None = None
        self._empty_since: datetime | None = None
        # zone id -> HeatSession of the warm-up being measured
        self._heat_sessions: dict[str, HeatSession] = {}
        self.models: dict[str, RoomModel] = {}
        # zone id -> {"reached": when the room reached comfort, "capped": lead hit the maximum}
        self._preheat_info: dict[str, dict[str, Any]] = {}
        self.cool_rates: dict[str, float] = {}
        # zone id -> (start, room at start, sum of outdoor readings, number of readings,
        #             last idle reading time, room at that reading)
        self._cool_sessions: dict[str, tuple[datetime, float, float, int, datetime, float]] = {}
        self._coast_until: dict[str, datetime] = {}
        self._coast_cancelled: dict[str, datetime] = {}
        self.coasting: dict[str, bool] = {}
        self.arrival = ArrivalWatcher()
        self.house_device_id: str | None = None
        self._preheat_until: dict[str, datetime] = {}
        self._humid_since: dict[str, datetime] = {}
        self.mould_risk: dict[str, bool] = {}
        self.mould_reason: dict[str, str] = {}
        # key (zone id or "watch:<humidity sensor>") -> what the panel and sensors show
        self.humidity_view: dict[str, dict[str, Any]] = {}
        self._watched: list[tuple[str, str, str | None]] | None = None
        self.air_rooms: list[str] = []
        self.runs: list[dict[str, Any]] = []
        self._hdd_at: datetime | None = None
        self._meter_reminded: datetime | None = None
        # zone id -> end of the schedule period in which its AC already reached the target
        self._ac_done: dict[str, datetime] = {}
        self._vent_last: datetime | None = None
        self._setup_at = dt_util.utcnow()
        self.preheating: dict[str, bool] = {}
        self._windows_seen: dict[str, bool] = {}
        self.window_detector = WindowDetector()
        self.windows_detected: dict[str, bool] = {}
        self._offline_notified: set[str] = set()
        self.trv_offsets: dict[str, float] = {}  # valve entity -> °C it reads above the room
        self._deliveries: dict[str, Delivery] = {}
        self.exercise_until: datetime | None = None
        self._exercise_done: str | None = None  # local date of the last valve exercise
        self.battery_low: dict[str, bool] = {}  # battery entity -> low (reported)
        self._ac_power_last: dict[str, tuple[float, datetime]] = {}
        # heater plug or heater entity -> (watts, since): electric heater energy
        self._heater_last: dict[str, tuple[float, datetime]] = {}
        self.gas_rate_learned: float | None = None
        self.gas_calibrations = 0
        self.gas_baseline: dict[str, Any] | None = None
        self.last_manual_reading: tuple[float, str] | None = None
        self.anyone_home: bool | None = None
        self._departed_at: datetime | None = None
        # rooms linked to their own people: zone id -> last departure, arrival, empty since
        self._zone_departed_at: dict[str, datetime] = {}
        self.zone_arrival: dict[str, ArrivalWatcher] = {}
        self._zone_empty_since: dict[str, datetime] = {}
        self.zone_home: dict[str, bool | None] = {}
        self._last_sent: dict[str, tuple[float, datetime]] = {}
        self._unsubs: list = []
        self._debounce_unsub = None
        self._eval_lock = asyncio.Lock()

    # ------------------------------------------------------------------ config
    @property
    def config(self) -> dict[str, Any]:
        return effective_config(self.entry)

    @property
    def name(self) -> str:
        return self.config.get(CONF_NAME, "Home")

    @property
    def zones(self) -> list[dict[str, Any]]:
        return list(self.config.get(CONF_ZONES, []))

    @property
    def language_setting(self) -> str | None:
        """The language chosen in HeatWise, None to follow Home Assistant."""
        value = self.config.get(CONF_LANGUAGE, LANG_AUTO)
        return None if value in (None, "", LANG_AUTO) else value

    @property
    def language(self) -> str:
        return self.language_setting or self.hass.config.language or "en"

    @property
    def has_ac(self) -> bool:
        return any(z.get(CONF_ZONE_ACS) for z in self.zones)

    @property
    def has_power(self) -> bool:
        """HeatWise can tell when the burner runs (plug, flame sensor or thermostat)."""
        return self.burner_source is not None

    @property
    def burner_source(self) -> str | None:
        c = self.config
        if c.get(CONF_BOILER_POWER):
            return BURNER_PLUG
        if c.get(CONF_FLAME_SENSOR):
            return BURNER_FLAME
        if c.get(CONF_BURNER_FROM_THERMOSTAT) and c.get(CONF_BOILER):
            return BURNER_THERMOSTAT
        return None

    def _burner_running(self, state: State | None) -> bool:
        """Does this state of the burner source mean the flame is on?"""
        source = self.burner_source
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return False
        if source == BURNER_PLUG:
            power = _float(state)
            return power is not None and power > self._burner_threshold
        if source == BURNER_FLAME:
            return state.state == "on"
        if source == BURNER_THERMOSTAT:
            return state.attributes.get("hvac_action") == "heating"
        return False

    def _burner_weight_value(self, state: State | None) -> float | None:
        """What the gas of a burn is weighed by: the modulation, else the plug power."""
        mod = self.config.get(CONF_MODULATION_SENSOR)
        if mod:
            return _float(self._state(mod))
        if self.burner_source == BURNER_PLUG:
            return _float(state)
        return None

    def _burner_entity(self) -> str | None:
        source = self.burner_source
        if source == BURNER_PLUG:
            return self.config[CONF_BOILER_POWER]
        if source == BURNER_FLAME:
            return self.config[CONF_FLAME_SENSOR]
        if source == BURNER_THERMOSTAT:
            return self.config[CONF_BOILER]
        return None

    def _house_temps(self) -> engine.Temps:
        c = self.config
        return engine.Temps(
            comfort=float(c.get(CONF_COMFORT, DEFAULT_COMFORT)),
            eco=float(c.get(CONF_ECO, DEFAULT_ECO)),
            away=float(c.get(CONF_AWAY, DEFAULT_AWAY)),
            frost=float(c.get(CONF_FROST, DEFAULT_FROST)),
        )

    def _zone_temps(self, zone: dict[str, Any]) -> engine.Temps:
        house = self._house_temps()
        return engine.Temps(
            comfort=float(zone.get(CONF_COMFORT, house.comfort)),
            eco=float(zone.get(CONF_ECO, house.eco)),
            away=float(zone.get(CONF_AWAY, house.away)),
            frost=house.frost,
        )

    def zone_ids(self) -> list[str]:
        """The house and every configured room."""
        return [HOUSE_ZONE_ID, *(z[CONF_ZONE_ID] for z in self.zones)]

    def zone_name(self, zone_id: str) -> str:
        if zone_id == HOUSE_ZONE_ID:
            return self.name
        for zone in self.zones:
            if zone[CONF_ZONE_ID] == zone_id:
                return zone[CONF_ZONE_NAME]
        return zone_id

    # --------------------------------------------------------------- lifecycle
    async def async_setup(self) -> None:
        data = await self.store.async_load() or {}
        self.control_enabled = data.get("control", True)
        self.use_ac = data.get("use_ac", True)
        self.presets = {k: tuple(v) for k, v in data.get("presets", {}).items()}
        self.enabled = data.get("enabled", {})
        self.overrides = {k: tuple(v) for k, v in data.get("overrides", {}).items()}
        self.ac_owned = set(data.get("ac_owned", []))
        configured = {ac for zone in self.zones for ac in zone.get(CONF_ZONE_ACS, [])}
        if self.ac_owned - configured:
            # The room of an AC HeatWise had switched on was removed in the options.
            self.hass.async_create_task(self.async_release_acs(self.ac_owned - configured))
        self.ac_blocked = data.get("ac_blocked", {})
        self.previous_source = data.get("source", engine.SOURCE_BOILER)
        self.previous_warm_off = data.get("warm_off", False)
        burner = data.get("burner", {})
        same_day = burner.get("day") == self.burner_day
        if same_day:
            self.burner_seconds = float(burner.get("seconds", 0))
        self.burner_total_seconds = float(burner.get("total_seconds", 0))
        # before 0.7 every burner second counted the same
        self.burner_load_seconds = float(burner.get("load_seconds", self.burner_total_seconds))
        self.power_ref = burner.get("power_ref")
        gas = data.get("gas", {})
        self.gas_total_m3 = float(gas.get("total_m3", 0))
        stored = data.get("periods", {})
        keys = stored.get("keys", {})
        for period in STORED_PERIODS:
            if keys.get(period) == self.period_keys[period]:
                self.period_values[period].update(stored.get("values", {}).get(period, {}))
        self.last_week = stored.get("last_week")
        self.last_month = stored.get("last_month")
        self.last_month_key = stored.get("last_month_key")
        self.prev_month = stored.get("prev_month")
        self.prev_month_key = stored.get("prev_month_key")
        self._roll_stored_periods(keys, stored.get("values", {}))
        if data.get("periods_version", 0) < 2:
            self._migrate_periods(gas, same_day)
        if "totals" in data:
            for metric in TOTAL_METRICS:
                self.totals[metric] = float(data["totals"].get(metric, 0.0))
        else:
            # first start with totals: begin from what this year counted so far
            year = self.period_values.get("year", {})
            for metric in TOTAL_METRICS:
                self.totals[metric] = float(year.get(metric, 0.0))
        self.gas_rate_learned = gas.get("rate_learned")
        self.gas_calibrations = int(gas.get("calibrations", 0))
        self.gas_baseline = gas.get("baseline")
        if self.gas_baseline is not None:
            self.gas_baseline.setdefault("load_s", self.gas_baseline.get("burner_s", 0.0))
            self.gas_baseline.setdefault("source", METER_SOURCE_SENSOR)
        manual = gas.get("last_manual")
        self.last_manual_reading = tuple(manual) if manual else None
        self._month_reported = stored.get("month_reported")
        self.heat_rates = {k: float(v) for k, v in data.get("heat_rates", {}).items()}
        self.heat_samples = {
            k: [list(map(float, p)) for p in v if isinstance(p, list | tuple) and len(p) == 2]
            for k, v in data.get("heat_samples", {}).items()
        }
        self.cool_rates = {k: float(v) for k, v in data.get("cool_rates", {}).items()}
        self.models = {k: RoomModel.from_dict(v) for k, v in (data.get("room_models") or {}).items()}
        self._exercise_done = data.get("exercise_done")
        self.battery_low = {eid: True for eid in data.get("battery_low", [])}
        self._empty_since = dt_util.parse_datetime(data.get("empty_since") or "")
        for zid, since in (data.get("zone_empty_since") or {}).items():
            parsed = dt_util.parse_datetime(since or "")
            if parsed is not None:
                self._zone_empty_since[zid] = parsed
        # humidity counters survive a restart, so a reboot does not reset the 2 h wait
        for zid, item in data.get("mould", {}).items():
            since = dt_util.parse_datetime(item.get("since") or "")
            if since is not None:
                self._humid_since[zid] = since
            if item.get("risk"):
                self.mould_risk[zid] = True
            if item.get("reason"):
                self.mould_reason[zid] = item["reason"]
        self._vent_last = dt_util.parse_datetime(data.get("vent_last") or "")
        self._meter_reminded = dt_util.parse_datetime(data.get("meter_reminded") or "")
        self.runs = [r for r in data.get("runs", []) if isinstance(r, dict) and "device" in r]
        self._fallback_preset_before = data.get("fallback_preset_before")
        for zid, until in data.get("ac_done", {}).items():
            when = dt_util.parse_datetime(until or "")
            if when is not None:
                self._ac_done[zid] = when
        self._setup_at = dt_util.utcnow()

        self._unsubs.append(
            async_track_state_change_event(
                self.hass, self._tracked_entities(), self._on_state_change
            )
        )
        self._unsubs.append(
            async_track_time_interval(
                self.hass, self._on_interval, timedelta(seconds=EVAL_INTERVAL_SECONDS)
            )
        )
        self._unsubs.append(
            async_track_time_change(
                self.hass, self._on_report_time, hour=REPORT_HOUR, minute=0, second=0
            )
        )
        # book the burner run in progress when Home Assistant stops (update, restart)
        self._unsubs.append(self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, self._on_stop))
        self.heat_demand = self._boiler_demand(self._state(self.config.get(CONF_BOILER)))
        if self.config.get(CONF_HOT_WATER_SENSOR):
            hw = self._state(self.config[CONF_HOT_WATER_SENSOR])
            self._hot_water_on = hw is not None and hw.state == "on"
        if self.has_power:
            state = self.hass.states.get(self._burner_entity())
            if self._burner_running(state):
                self.burner_on_since = dt_util.utcnow()
                self.burner_power = self._burner_weight_value(state)
        if self.config.get(CONF_GAS_METER):
            self._gas_meter_update(self.hass.states.get(self.config[CONF_GAS_METER]))
        self.async_schedule_evaluate(delay=5)

    async def async_unload(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._debounce_unsub:
            self._debounce_unsub()
            self._debounce_unsub = None
        self._flush_burner(dt_util.utcnow())
        await self.store.async_save(self._store_data())

    async def _on_stop(self, _event: Event) -> None:
        """Home Assistant is stopping: keep the gas of a burner run still in progress."""
        self._flush_burner(dt_util.utcnow())
        # A restart looks the same as a shutdown here, so this is off by default:
        # the thermostat would be switched back and forth on every restart.
        if self.control_enabled and self.config.get(CONF_FALLBACK_ON_STOP, False):
            await self.async_apply_fallback()
        await self.store.async_save(self._store_data())

    async def async_apply_fallback(self) -> None:
        """Leave the main thermostat safe while HeatWise is not in charge."""
        await apply_fallback(self.hass, self.config, self._remember_preset)

    def _remember_preset(self, preset: str | None) -> None:
        self._fallback_preset_before = preset
        self._save()

    def _needs_restore(self) -> bool:
        """The thermostat sits in the fallback preset (set by HeatWise, the user or a watchdog)."""
        if self._fallback_preset_before:
            return True
        c = self.config
        if c.get(CONF_FALLBACK) != FALLBACK_PRESET or not c.get(CONF_FALLBACK_PRESET):
            return False
        state = self._state(c.get(CONF_BOILER))
        if state is None or state.attributes.get("preset_mode") != c[CONF_FALLBACK_PRESET]:
            self._restore_notified = False  # out of the fallback preset: tell again next time
            return False
        return True

    async def _restore_after_fallback(self) -> None:
        """Back in charge: take the thermostat out of the fallback preset so it follows HeatWise."""
        before, self._fallback_preset_before = self._fallback_preset_before, None
        self._save()
        c = self.config
        boiler = c.get(CONF_BOILER)
        state = self._state(boiler)
        if state is None:
            return
        presets = state.attributes.get("preset_modes") or []
        fallback = c.get(CONF_FALLBACK_PRESET)
        current = state.attributes.get("preset_mode")
        # Only the preset it had before, or "manual": never one nobody chose (away, boost...).
        target = before if before in presets and before != fallback else None
        if target is None and "manual" in presets and fallback != "manual":
            target = "manual"
        if target is None:
            if current == fallback and not self._restore_notified:
                self._restore_notified = True
                _LOGGER.warning(
                    "HeatWise cannot tell which preset %s had before %s: leaving it as it is", boiler, fallback
                )
                self.hass.async_create_task(
                    self.notify(
                        notify_text("restore_title", self.language),
                        notify_text("restore", self.language, device=state.name, preset=current),
                    )
                )
            return
        self._restore_notified = False
        if current != target:
            await self._call("climate", "set_preset_mode", {ATTR_ENTITY_ID: boiler, "preset_mode": target})
            # some thermostats drop a temperature sent right after a preset: send it again soon
            self.async_schedule_evaluate(delay=5)

    def _store_data(self) -> dict[str, Any]:
        return {
            "control": self.control_enabled,
            "use_ac": self.use_ac,
            "presets": self.presets,
            "enabled": self.enabled,
            "overrides": self.overrides,
            "ac_owned": sorted(self.ac_owned),
            "ac_blocked": self.ac_blocked,
            "source": self.previous_source,
            "warm_off": self.previous_warm_off,
            "burner": {
                "day": self.burner_day,
                "seconds": self.burner_runtime_seconds,
                "total_seconds": self.burner_total_live_seconds,
                "load_seconds": self.burner_load_live_seconds,
                "power_ref": self.power_ref,
            },
            "periods": {
                "keys": self.period_keys,
                "values": self.period_values,
                "last_week": self.last_week,
                "last_month": self.last_month,
                "last_month_key": self.last_month_key,
                "prev_month": self.prev_month,
                "prev_month_key": self.prev_month_key,
                "month_reported": self._month_reported,
            },
            "heat_rates": self.heat_rates,
            "heat_samples": self.heat_samples,
            "cool_rates": self.cool_rates,
            "room_models": {k: m.as_dict() for k, m in self.models.items()},
            "exercise_done": self._exercise_done,
            "battery_low": sorted(eid for eid, low in self.battery_low.items() if low),
            "empty_since": self._empty_since.isoformat() if self._empty_since else None,
            "zone_empty_since": {zid: t.isoformat() for zid, t in self._zone_empty_since.items()},
            "mould": {
                zid: {
                    "since": self._humid_since[zid].isoformat() if zid in self._humid_since else None,
                    "risk": bool(self.mould_risk.get(zid)),
                    "reason": self.mould_reason.get(zid),
                }
                for zid in set(self._humid_since) | {z for z, on in self.mould_risk.items() if on}
            },
            "vent_last": self._vent_last.isoformat() if self._vent_last else None,
            "ac_done": {zid: when.isoformat() for zid, when in self._ac_done.items()},
            "meter_reminded": self._meter_reminded.isoformat() if self._meter_reminded else None,
            "runs": self.runs,
            "fallback_preset_before": self._fallback_preset_before,
            "periods_version": 2,
            "totals": dict(self.totals),
            "gas": {
                "total_m3": self.gas_total_live,
                "rate_learned": self.gas_rate_learned,
                "calibrations": self.gas_calibrations,
                "baseline": self.gas_baseline,
                "last_manual": self.last_manual_reading,
            },
        }

    @callback
    def _save(self) -> None:
        self.store.async_delay_save(self._store_data, 10)

    def _tracked_entities(self) -> list[str]:
        c = self.config
        ids: list[str] = []
        for key in (
            CONF_BOILER,
            CONF_HOUSE_SENSOR,
            CONF_HOUSE_HUMIDITY,
            CONF_OUTDOOR,
            CONF_SCHEDULE,
            CONF_SCHEDULE_OFFDAY,
            CONF_WORKDAY,
            CONF_GAS_PRICE_ENTITY,
            CONF_EL_PRICE_ENTITY,
            CONF_BOILER_POWER,
            CONF_FLAME_SENSOR,
            CONF_MODULATION_SENSOR,
            CONF_HOT_WATER_SENSOR,
            CONF_GAS_METER,
        ):
            if c.get(key):
                ids.append(c[key])
        ids.extend(c.get(CONF_PERSONS, []))
        for eid in c.get(CONF_ARRIVAL_SENSORS, []):
            ids.append(eid)
            ids.append(ArrivalWatcher.direction_entity(eid))
        ids.extend(c.get(CONF_WINDOWS, []))
        for zone in self.zones:
            for key in (CONF_ZONE_SENSOR, CONF_ZONE_HUMIDITY, CONF_SCHEDULE, CONF_SCHEDULE_OFFDAY):
                if zone.get(key):
                    ids.append(zone[key])
            for key in (
                CONF_ZONE_TRVS, CONF_ZONE_ACS, CONF_WINDOWS, CONF_ZONE_AC_POWER, CONF_ZONE_HEATER_POWER, CONF_PERSONS
            ):
                ids.extend(zone.get(key, []))
            for eid in zone.get(CONF_ARRIVAL_SENSORS, []):
                ids.append(eid)
                ids.append(ArrivalWatcher.direction_entity(eid))
        return sorted(set(ids))

    # ------------------------------------------------------------------ events
    @callback
    def _on_interval(self, _now: datetime) -> None:
        now = dt_util.utcnow()
        if self.burner_on_since is not None and (now - self.burner_on_since).total_seconds() >= BURNER_BOOK_SECONDS:
            # a long run is booked as it goes, so even a crash loses only a few minutes
            self._flush_burner(now)
            self._save()
        for zone in self.zones:
            for eid in zone.get(CONF_ZONE_AC_POWER, []):
                self._integrate_ac_power(zone, eid, self.hass.states.get(eid))
            self._integrate_heaters(zone)
        self.hass.async_create_task(self._check_offline())
        self.hass.async_create_task(self._check_batteries())
        self.async_schedule_evaluate(delay=0)

    @callback
    def _on_state_change(self, event: Event) -> None:
        entity_id: str = event.data["entity_id"]
        old: State | None = event.data.get("old_state")
        new: State | None = event.data.get("new_state")
        c = self.config
        left = old is not None and new is not None and old.state == "home" and new.state != "home"
        if left and entity_id in c.get(CONF_PERSONS, []):
            self._departed_at = dt_util.utcnow()
        if left:
            for zone in self.zones:
                if entity_id in zone.get(CONF_PERSONS, []):
                    self._zone_departed_at[zone[CONF_ZONE_ID]] = dt_util.utcnow()
        if entity_id == c.get(CONF_GAS_METER):
            self._gas_meter_update(new)
        if entity_id == c.get(CONF_HOT_WATER_SENSOR):
            self._hot_water_changed(new)
        if entity_id == c.get(CONF_MODULATION_SENSOR) and self.burner_on_since is not None:
            self._flush_burner(dt_util.utcnow())
            self.burner_power = _float(new)
        if entity_id in (c.get(CONF_BOILER_POWER), c.get(CONF_FLAME_SENSOR)) and entity_id == self._burner_entity():
            self._track_burner(new)
        elif entity_id == c.get(CONF_BOILER):
            self._boiler_changed(new)
            if self.burner_source == BURNER_THERMOSTAT:
                self._track_burner(new)
            self._detect_manual(HOUSE_ZONE_ID, entity_id, old, new)
        elif entity_id in (c.get(CONF_SCHEDULE), c.get(CONF_SCHEDULE_OFFDAY), c.get(CONF_WORKDAY)):
            if old is not None and new is not None and old.state != new.state:
                self._schedule_changed(None)
                if entity_id == c.get(CONF_WORKDAY):
                    for zone in self.zones:
                        if zone.get(CONF_SCHEDULE_OFFDAY):
                            self._schedule_changed(zone[CONF_ZONE_ID])
        for zone in self.zones:
            zid = zone[CONF_ZONE_ID]
            if entity_id in zone.get(CONF_ZONE_TRVS, []):
                self._detect_manual(zid, entity_id, old, new)
                if self._heater_rated(zone):
                    self._integrate_heater(entity_id, self._heater_watts(zone, new))
            elif entity_id in zone.get(CONF_ZONE_HEATER_POWER, []):
                self._integrate_heater(entity_id, max(_float(new) or 0.0, 0.0))
            elif entity_id in zone.get(CONF_ZONE_AC_POWER, []):
                self._integrate_ac_power(zone, entity_id, old)
                self._ac_power_last[entity_id] = (_float(new) or 0.0, dt_util.utcnow())
            elif entity_id in zone.get(CONF_ZONE_ACS, []):
                self._detect_ac_change(entity_id, old, new)
            elif entity_id in (zone.get(CONF_SCHEDULE), zone.get(CONF_SCHEDULE_OFFDAY)):
                if old is not None and new is not None and old.state != new.state:
                    self._schedule_changed(zid)
        self.async_schedule_evaluate()

    @callback
    def async_schedule_evaluate(self, delay: float = DEBOUNCE_SECONDS) -> None:
        if self._debounce_unsub:
            self._debounce_unsub()
        self._debounce_unsub = async_call_later(self.hass, delay, self._debounced)

    async def _debounced(self, _now: datetime) -> None:
        self._debounce_unsub = None
        await self.async_evaluate()

    def _recently_sent(self, entity_id: str, value: float | None) -> bool:
        sent = self._last_sent.get(entity_id)
        if sent is None:
            return False
        sent_value, when = sent
        fresh = dt_util.utcnow() - when < timedelta(seconds=OWN_COMMAND_GRACE_SECONDS)
        return fresh or (value is not None and abs(sent_value - value) < 0.01)

    @callback
    def _detect_manual(
        self, zone_id: str, entity_id: str, old: State | None, new: State | None
    ) -> None:
        """A target change we did not send is a manual change by a person."""
        if not self.control_enabled or old is None or new is None:
            return
        before = _float(old, ATTR_TEMPERATURE)
        after = _float(new, ATTR_TEMPERATURE)
        if before is None or after is None or abs(before - after) < 0.01:
            return
        if self._recently_sent(entity_id, after):
            return
        self.set_override(zone_id, to_celsius(after, ha_unit(self.hass)), evaluate=False)
        _LOGGER.info("Manual change on %s to %s, kept for a while", entity_id, after)

    @callback
    def _detect_ac_change(self, entity_id: str, old: State | None, new: State | None) -> None:
        if old is None or new is None or old.state == new.state:
            return
        if self._recently_sent(entity_id, None):
            return
        if entity_id in self.ac_owned and new.state == "off":
            # Someone switched off an AC we were running: respect it for a while.
            self.ac_owned.discard(entity_id)
            self.ac_blocked[entity_id] = (
                dt_util.utcnow() + timedelta(minutes=self._override_minutes)
            ).isoformat()
            self._save()

    @callback
    def _schedule_changed(self, zone_id: str | None) -> None:
        """A schedule step ends manual changes of the zones that follow it."""
        affected = [HOUSE_ZONE_ID] if zone_id is None else [zone_id]
        if zone_id is None:
            affected += [
                z[CONF_ZONE_ID] for z in self.zones if not self.zone_schedule(z)
            ]
        changed = False
        for zid in affected:
            if self.overrides.pop(zid, None) is not None:
                changed = True
        if changed:
            self._save()

    @property
    def _burner_threshold(self) -> float:
        return float(self.config.get(CONF_BURNER_THRESHOLD, DEFAULT_BURNER_THRESHOLD))

    @property
    def _override_minutes(self) -> int:
        return int(self.config.get(CONF_OVERRIDE_MINUTES, DEFAULT_OVERRIDE_MINUTES))

    # ------------------------------------------------------------- burner
    @property
    def split_hot_water(self) -> bool:
        """Count hot water apart: a hot water sensor, or the burner plus the heat call."""
        c = self.config
        if not c.get(CONF_SPLIT_HOT_WATER, True) or not self.has_power:
            return False
        if c.get(CONF_HOT_WATER_SENSOR):
            return True
        # with the thermostat as the burner every burn is heating: hot water is invisible
        return bool(c.get(CONF_BOILER)) and self.burner_source != BURNER_THERMOSTAT

    @property
    def gas_by_power(self) -> bool:
        if not (self.burner_source == BURNER_PLUG or self.config.get(CONF_MODULATION_SENSOR)):
            return False
        return bool(self.config.get(CONF_GAS_BY_POWER, True))

    @callback
    def _hot_water_changed(self, new: State | None) -> None:
        on = new is not None and new.state == "on"
        if on == self._hot_water_on:
            return
        if self.burner_on_since is not None:
            self._flush_burner(dt_util.utcnow())
        self._hot_water_on = on

    @staticmethod
    def _boiler_demand(state: State | None) -> bool | None:
        """Does the main thermostat call for heat? None when it cannot be told."""
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        if state.state == "off":
            return False
        action = state.attributes.get("hvac_action")
        if action is not None:
            return action in HEAT_ACTIONS
        target = _float(state, ATTR_TEMPERATURE)
        current = _float(state, "current_temperature")
        if target is None or current is None:
            return None
        return current < target

    @callback
    def _boiler_changed(self, new: State | None) -> None:
        """Close the burner slice at every change of the heat call, so it is split right."""
        demand = self._boiler_demand(new)
        if demand == self.heat_demand:
            return
        now = dt_util.utcnow()
        if self.burner_on_since is not None:
            self._flush_burner(now)
        if self.heat_demand is not False and demand is False:
            self._demand_off_at = now
        self.heat_demand = demand

    def _weight(self) -> float:
        if not self.gas_by_power:
            return 1.0
        return power_weight(self.burner_power, self.power_ref)

    def _slice(self, now: datetime) -> tuple[float, float, float]:
        """The running burner slice: (seconds, hot water seconds, weight)."""
        if self.burner_on_since is None:
            return 0.0, 0.0, 1.0
        start = self.burner_on_since
        seconds = max(0.0, (now - start).total_seconds())
        dhw = 0.0
        if self.split_hot_water and self.config.get(CONF_HOT_WATER_SENSOR):
            dhw = seconds if self._hot_water_on else 0.0
        elif self.split_hot_water:
            _heat, dhw = split_hot_water(
                start, now, self.heat_demand is not False, self._demand_off_at, HOT_WATER_GRACE_SECONDS
            )
        return seconds, dhw, self._weight()

    @callback
    def _flush_burner(self, now: datetime) -> None:
        """Book the burner time since it started (or since the last flush)."""
        if self.burner_on_since is None:
            return
        seconds, dhw_s, weight = self._slice(now)
        self.burner_seconds += seconds
        self.burner_total_seconds += seconds
        self.burner_load_seconds += seconds * weight
        gas = seconds * weight / 3600 * self.gas_rate
        dhw_gas = dhw_s * weight / 3600 * self.gas_rate
        self.gas_total_m3 += gas
        self._add_period("gas_m3", gas)
        self._add_period("burner_h", seconds / 3600)
        if dhw_s:
            self._add_period("dhw_m3", dhw_gas)
            self._add_period("dhw_h", dhw_s / 3600)
        price = self.gas_price_kwh
        if price is not None:
            self._add_period("gas_cost", gas * self.gas_kwh_per_m3 * price)
            if dhw_s:
                self._add_period("dhw_cost", dhw_gas * self.gas_kwh_per_m3 * price)
        self.power_ref = update_power_ref(self.power_ref, self.burner_power, seconds)
        add_slice(
            self.runs, DEVICE_BOILER, self.burner_on_since, now, gas,
            gas * self.gas_kwh_per_m3 * price if price is not None else None,
            hot_water=dhw_gas,
            reason=self.plan.house_reason if self.plan else None,
            zones=self._demand_zone_names(),
        )
        self.burner_on_since = now

    @callback
    def _roll_burner_day(self) -> None:
        today = dt_util.now().date().isoformat()
        if today == self.burner_day:
            return
        self._flush_burner(dt_util.utcnow())
        self.burner_day = today
        self.burner_seconds = 0.0
        self._roll_periods()
        self._save()

    @callback
    def _track_burner(self, new: State | None) -> None:
        self._roll_burner_day()
        power = self._burner_weight_value(new)
        running = self._burner_running(new)
        now = dt_util.utcnow()
        if running and self.burner_on_since is None:
            self.burner_on_since = now
            self.burner_power = power
        elif running:
            # the fan speed changed: book the time at the old power first
            self._flush_burner(now)
            self.burner_power = power
        elif self.burner_on_since is not None:
            self._flush_burner(now)
            self.burner_on_since = None
            self.burner_power = None
            self._save()

    # ------------------------------------------------------------------ gas
    @property
    def gas_rate(self) -> float:
        """m³ of gas per burner hour: learned from the meter, else the option."""
        if self.gas_rate_learned:
            return float(self.gas_rate_learned)
        return self.equipment.gas_rate_default

    @property
    def equipment(self) -> Equipment:
        return resolve_equipment(self.config)

    @property
    def gas_kwh_per_m3(self) -> float:
        return float(self.config.get(CONF_GAS_KWH_PER_M3, DEFAULT_GAS_KWH_PER_M3))

    def _live_seconds(self) -> float:
        if self.burner_on_since is None:
            return 0.0
        return max(0.0, (dt_util.utcnow() - self.burner_on_since).total_seconds())

    def _live_gas(self) -> tuple[float, float]:
        """Gas of the burner run still in progress: (all m³, hot water m³)."""
        seconds, dhw_s, weight = self._slice(dt_util.utcnow())
        rate = weight / 3600 * self.gas_rate
        return seconds * rate, dhw_s * rate

    @property
    def burner_total_live_seconds(self) -> float:
        return self.burner_total_seconds + self._live_seconds()

    @property
    def burner_load_live_seconds(self) -> float:
        seconds, _dhw, weight = self._slice(dt_util.utcnow())
        return self.burner_load_seconds + seconds * weight

    @property
    def gas_today_live(self) -> float:
        return self.period_value("gas_m3", "today")

    @property
    def gas_total_live(self) -> float:
        return self.gas_total_m3 + self._live_gas()[0]

    @property
    def gas_price_kwh(self) -> float | None:
        return self._price(CONF_GAS_PRICE_ENTITY, CONF_GAS_PRICE)

    @property
    def gas_cost_today(self) -> float | None:
        if self.gas_price_kwh is None:
            return None
        return self.period_value("gas_cost", "today")

    # ------------------------------------------------------------- periods
    @callback
    def _migrate_periods(self, gas: dict[str, Any], same_day: bool) -> None:
        """Fill the periods from the gas counted by 0.3.x/0.4.x (only the day and total existed).

        Gas tracking was first released in November 2026, so everything counted
        before this version belongs to this month and this year.
        """
        today = self.period_values["today"]
        if same_day and not today["gas_m3"]:
            today["gas_m3"] = float(gas.get("today_m3", 0))
        if dt_util.now().date().isoformat() < "2026-12-01":
            for period in ("month", "year"):
                values = self.period_values[period]
                values["gas_m3"] = max(values["gas_m3"], self.gas_total_m3, today["gas_m3"])
        price = self.gas_price_kwh
        if price is not None:
            for values in self.period_values.values():
                if not values["gas_cost"] and values["gas_m3"]:
                    values["gas_cost"] = values["gas_m3"] * self.gas_kwh_per_m3 * price
        self._save()

    def _roll_stored_periods(self, keys: dict[str, str], values: dict[str, dict[str, float]]) -> None:
        """Home Assistant was off when a week or a month ended: keep what it counted.

        Without this the week and the month that ended during the restart were
        dropped, and the Sunday and first-of-the-month reports had nothing to compare.
        """
        today = dt_util.now().date()
        last_week_key = "{}-W{:02d}".format(*(today - timedelta(days=7)).isocalendar()[:2])
        if keys.get("week") == last_week_key and keys.get("week") != self.period_keys["week"]:
            self.last_week = dict(values.get("week") or self._empty_period())
        last_month_key = (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
        if keys.get("month") == last_month_key and keys.get("month") != self.period_keys["month"]:
            if self.last_month_key != last_month_key:
                self.prev_month, self.prev_month_key = self.last_month, self.last_month_key
            self.last_month = dict(values.get("month") or self._empty_period())
            self.last_month_key = last_month_key

    @staticmethod
    def _empty_period() -> dict[str, float]:
        return {
            "gas_m3": 0.0,
            "gas_cost": 0.0,
            "ac_kwh": 0.0,
            "ac_cost": 0.0,
            "burner_h": 0.0,
            "dhw_m3": 0.0,
            "dhw_cost": 0.0,
            "dhw_h": 0.0,
            "hdd": 0.0,
            "ac_gas_cost": 0.0,  # what the ACs' heat would have cost from gas
            "heater_kwh": 0.0,  # electric heaters
            "heater_cost": 0.0,
        }

    @staticmethod
    def _current_period_keys() -> dict[str, str]:
        today = dt_util.now().date()
        return {
            "today": today.isoformat(),
            "week": "{}-W{:02d}".format(*today.isocalendar()[:2]),
            "month": today.strftime("%Y-%m"),
            "year": str(today.year),
        }

    @callback
    def _roll_periods(self) -> None:
        keys = self._current_period_keys()
        for period in STORED_PERIODS:
            if keys[period] != self.period_keys.get(period):
                if period == "week" and self.period_keys.get("week"):
                    self.last_week = dict(self.period_values["week"])
                if period == "month" and self.period_keys.get("month"):
                    self.prev_month, self.prev_month_key = self.last_month, self.last_month_key
                    self.last_month = dict(self.period_values["month"])
                    self.last_month_key = self.period_keys["month"]
                self.period_values[period] = self._empty_period()
        self.period_keys = keys

    @callback
    def _add_period(self, metric: str, amount: float) -> None:
        if metric in self.totals:
            self.totals[metric] += amount
        self._roll_periods()
        for period in STORED_PERIODS:
            values = self.period_values[period]
            values[metric] = values.get(metric, 0.0) + amount

    def period_value(self, metric: str, period: str) -> float:
        """Booked value plus the part of a burner run still in progress."""
        value = self.period_values.get(period, {}).get(metric, 0.0)
        if self.period_keys.get(period) != self._current_period_keys()[period]:
            value = 0.0
        if self.burner_on_since is None:
            return value
        live_gas, live_dhw = self._live_gas()
        price = self.gas_price_kwh
        if metric == "burner_h":
            value += self._live_seconds() / 3600
        elif metric == "gas_m3":
            value += live_gas
        elif metric == "dhw_m3":
            value += live_dhw
        elif metric == "gas_cost" and price is not None:
            value += live_gas * self.gas_kwh_per_m3 * price
        elif metric == "dhw_cost" and price is not None:
            value += live_dhw * self.gas_kwh_per_m3 * price
        return value

    def total_value(self, metric: str) -> float:
        """A running total that never resets, with the burner run in progress."""
        value = self.totals.get(metric, 0.0)
        if self.burner_on_since is None:
            return value
        live_gas, live_dhw = self._live_gas()
        price = self.gas_price_kwh
        if metric == "dhw_m3":
            value += live_dhw
        elif metric == "gas_cost" and price is not None:
            value += live_gas * self.gas_kwh_per_m3 * price
        elif metric == "dhw_cost" and price is not None:
            value += live_dhw * self.gas_kwh_per_m3 * price
        return value

    def heating_cost_total(self) -> float:
        gas = self.total_value("gas_cost")
        if self.split_hot_water:
            gas -= self.total_value("dhw_cost")
        return max(gas, 0.0) + self.total_value("ac_cost") + self.total_value("heater_cost")

    @property
    def gas_price_m3(self) -> float | None:
        price = self.gas_price_kwh
        return price * self.gas_kwh_per_m3 if price is not None else None

    def heating_cost(self, period: str) -> float:
        """Gas for the heating plus the ACs and electric heaters; hot water is counted
        apart when it can be told."""
        gas = self.period_value("gas_cost", period)
        if self.split_hot_water:
            gas -= self.period_value("dhw_cost", period)
        return max(gas, 0.0) + self.period_value("ac_cost", period) + self.period_value("heater_cost", period)

    @property
    def has_ac_power(self) -> bool:
        return any(z.get(CONF_ZONE_AC_POWER) for z in self.zones)

    @property
    def has_heater_power(self) -> bool:
        """Electric heater energy is counted: from their plugs or their rated power."""
        return any(
            z.get(CONF_ZONE_TRVS) and (z.get(CONF_ZONE_HEATER_POWER) or self._heater_rated(z)) for z in self.zones
        )

    @property
    def has_electric_heaters(self) -> bool:
        return any(self.is_electric(z) for z in self.zones)

    def is_electric(self, zone: dict[str, Any]) -> bool:
        """The room's "valves" are electric heaters: said so, given a heater power,
        or a thermostat platform that only ever drives a heater switch."""
        trvs = zone.get(CONF_ZONE_TRVS, [])
        if not trvs:
            return False
        if zone.get(CONF_ZONE_ELECTRIC) or zone.get(CONF_ZONE_HEATER_POWER) or zone.get(CONF_ZONE_HEATER_WATTS):
            return True
        reg = er.async_get(self.hass)
        return any((e := reg.async_get(trv)) is not None and e.platform in ELECTRIC_PLATFORMS for trv in trvs)

    @staticmethod
    def _heater_rated(zone: dict[str, Any]) -> bool:
        """Energy estimated from the rated power: only without heater plugs."""
        return bool(zone.get(CONF_ZONE_HEATER_WATTS)) and not zone.get(CONF_ZONE_HEATER_POWER)

    @staticmethod
    def _heater_watts(zone: dict[str, Any], state: State | None) -> float:
        """Rated power while the heater thermostat says it heats, else 0."""
        if state is None or state.state in ("off", STATE_UNAVAILABLE, STATE_UNKNOWN):
            return 0.0
        action = state.attributes.get("hvac_action")
        if action is not None:
            heating = action == "heating"
        else:  # no action reported: heating while below its setpoint
            current = _float(state, "current_temperature")
            target = _float(state, "temperature")
            heating = current is not None and target is not None and current < target
        return float(zone.get(CONF_ZONE_HEATER_WATTS) or 0.0) if heating else 0.0

    @callback
    def _integrate_heaters(self, zone: dict[str, Any]) -> None:
        """Book the electric heater energy up to now (every minute)."""
        for eid in zone.get(CONF_ZONE_HEATER_POWER, []):
            self._integrate_heater(eid, max(_float(self.hass.states.get(eid)) or 0.0, 0.0))
        if self._heater_rated(zone):
            for trv in zone.get(CONF_ZONE_TRVS, []):
                self._integrate_heater(trv, self._heater_watts(zone, self.hass.states.get(trv)))

    @callback
    def _integrate_heater(self, key: str, watts: float) -> None:
        """Add the energy since the last reading of a heater plug or heater, at the
        power it had then; `watts` is the power from now on."""
        now = dt_util.utcnow()
        last = self._heater_last.get(key)
        self._heater_last[key] = (watts, now)
        if last is None:
            return
        last_watts, since = last
        seconds = min((now - since).total_seconds(), AC_POWER_MAX_GAP_SECONDS)
        if seconds <= 0 or last_watts <= 0:
            return
        kwh = last_watts * seconds / 3600 / 1000
        self._add_period("heater_kwh", kwh)
        price = self.electricity_price_kwh
        if price is not None:
            self._add_period("heater_cost", kwh * price)

    @property
    def electricity_price_kwh(self) -> float | None:
        """Price now: the price sensor, else the time-of-use tariff, else the flat price."""
        return self.electricity_tariff_now()[0]

    @property
    def electricity_tariff(self) -> list[tuple[int, int, float]]:
        try:
            return parse_tariff(self.config.get(CONF_EL_TARIFF))
        except ValueError:
            return []

    def _weekend_or_holiday(self) -> bool:
        if self.config.get(CONF_WORKDAY):
            return self._offday()
        return dt_util.now().weekday() >= 5

    def electricity_tariff_now(self) -> tuple[float | None, str]:
        """(price per kWh now, where it comes from: sensor, day_off, tariff, flat or none)."""
        value = _float(self._state(self.config.get(CONF_EL_PRICE_ENTITY)))
        if value is not None:
            return value, "sensor"
        if self.config.get(CONF_EL_PRICE_OFFDAY) is not None and self._weekend_or_holiday():
            return float(self.config[CONF_EL_PRICE_OFFDAY]), "day_off"
        now = dt_util.now()
        price = tariff_price(self.electricity_tariff, now.hour * 60 + now.minute)
        if price is not None:
            return price, "tariff"
        if self.config.get(CONF_EL_PRICE) is not None:
            return float(self.config[CONF_EL_PRICE]), "flat"
        return None, "none"

    def electricity_next_change(self) -> datetime | None:
        """When the tariff price changes next (None without a tariff or with a price sensor)."""
        if self.config.get(CONF_EL_PRICE_ENTITY) and self.electricity_tariff_now()[1] == "sensor":
            return None
        now = dt_util.now().replace(second=0, microsecond=0)
        minutes = tariff_next_change(self.electricity_tariff, now.hour * 60 + now.minute)
        return now + timedelta(minutes=minutes) if minutes is not None else None

    @callback
    def _integrate_ac_power(self, zone: dict[str, Any], entity_id: str, state: State | None) -> None:
        """Add the energy an AC used since the last reading, while it was heating."""
        now = dt_util.utcnow()
        last = self._ac_power_last.get(entity_id)
        watts = _float(state)
        self._ac_power_last[entity_id] = (watts or 0.0, now)
        if last is None:
            return
        last_watts, since = last
        seconds = min((now - since).total_seconds(), AC_POWER_MAX_GAP_SECONDS)
        if seconds <= 0 or last_watts <= 0:
            return
        heating = any(
            (st := self.hass.states.get(ac)) is not None and st.state == "heat"
            for ac in zone.get(CONF_ZONE_ACS, [])
        )
        if not heating:
            return
        kwh = last_watts * seconds / 3600 / 1000
        self._add_period("ac_kwh", kwh)
        price = self.electricity_price_kwh
        if price is not None:
            self._add_period("ac_cost", kwh * price)
        gas_price = self.gas_price_kwh
        if gas_price is not None:
            hybrid = self._hybrid()
            outdoor = self._outdoor()
            heat = kwh * engine.cop_at(outdoor if outdoor is not None else 7.0, hybrid)
            self._add_period("ac_gas_cost", heat / max(hybrid.boiler_efficiency, 0.5) * gas_price)
        zid = zone[CONF_ZONE_ID]
        zp = self.plan.zones.get(zid) if self.plan else None
        add_slice(
            self.runs, AC_PREFIX + zid, now - timedelta(seconds=seconds), now, kwh,
            kwh * price if price is not None else None,
            reason=zp.reason if zp else None,
            zones=[zone.get(CONF_ZONE_NAME, zid)],
        )

    @callback
    def _gas_meter_update(self, state: State | None) -> None:
        """A new index from the gas meter sensor (supplier integration, pulse counter…)."""
        value = _float(state)
        if value is not None:
            self._meter_reading(value, METER_SOURCE_SENSOR)

    @callback
    def async_manual_meter_reading(self, value: float) -> str:
        """An index read on the gas meter and typed in by hand. Returns the outcome."""
        if value < 0:
            raise MeterReadingError("meter_negative")
        action = meter_reading_action(self.gas_baseline, value, METER_SOURCE_MANUAL)
        if action == "too_low":
            raise MeterReadingError(
                "meter_too_low", last=f"{float(self.gas_baseline['meter']):g}"
            )
        outcome = self._meter_reading(value, METER_SOURCE_MANUAL)
        self.last_manual_reading = (value, dt_util.utcnow().isoformat())
        self._save()
        async_dispatcher_send(self.hass, SIGNAL_UPDATE.format(self.entry.entry_id))
        return outcome

    def _new_baseline(self, value: float, source: str) -> None:
        self.gas_baseline = {
            "meter": value,
            "burner_s": self.burner_total_live_seconds,
            "load_s": self.burner_load_live_seconds,
            "at": dt_util.utcnow().isoformat(),
            "source": source,
        }

    @callback
    def _meter_reading(self, value: float, source: str) -> str:
        """Learn the real gas use per burner hour from meter readings."""
        action = meter_reading_action(self.gas_baseline, value, source)
        if action in ("ignore", "too_low"):
            return action
        if action == "baseline":
            if self.gas_baseline is not None:
                # a new meter: older readings typed in by hand no longer apply
                self.last_manual_reading = None
            self._new_baseline(value, source)
            self._save()
            return "baseline"
        base = self.gas_baseline
        used = value - float(base["meter"])
        load_hours = (self.burner_load_live_seconds - float(base["load_s"])) / 3600
        rate, outcome = learned_rate(self.gas_rate_learned, used, load_hours)
        if outcome == "wait":
            # too little gas since the last reading: keep counting from it
            return "wait"
        if rate is not None:
            self.gas_rate_learned = rate
            self.gas_calibrations += 1
            _LOGGER.info("HeatWise learned %.3f m³ per burner hour", rate)
        else:
            _LOGGER.warning(
                "HeatWise ignored an implausible gas reading: %.2f m³ in %.1f burner hours", used, load_hours
            )
        self._new_baseline(value, source)
        self._save()
        return outcome

    @property
    def last_meter_reading(self) -> float | None:
        """The latest index HeatWise knows, typed in or from the sensor."""
        manual = self.last_manual_reading
        base = (self.gas_baseline or {}).get("meter")
        if manual and (base is None or manual[0] > float(base)):
            return manual[0]
        return float(base) if base is not None else None

    @property
    def burner_running(self) -> bool:
        return self.burner_on_since is not None

    @property
    def burner_runtime_seconds(self) -> float:
        extra = 0.0
        if self.burner_on_since is not None:
            extra = (dt_util.utcnow() - self.burner_on_since).total_seconds()
        return self.burner_seconds + extra

    # ------------------------------------------------------------ user actions
    @callback
    def set_override(self, zone_id: str, temperature: float, evaluate: bool = True) -> None:
        until = dt_util.utcnow() + timedelta(minutes=self._override_minutes)
        self.overrides[zone_id] = (float(temperature), until.isoformat())
        self._save()
        if evaluate:
            self.async_schedule_evaluate(delay=0)

    @callback
    def set_preset(self, zone_id: str, preset: str) -> None:
        until = None
        if preset == engine.PRESET_BOOST:
            until = (dt_util.utcnow() + timedelta(minutes=BOOST_MINUTES)).isoformat()
        self.presets[zone_id] = (preset, until)
        self.overrides.pop(zone_id, None)
        self._save()
        self.async_schedule_evaluate(delay=0)

    @callback
    def set_enabled(self, zone_id: str, enabled: bool) -> None:
        self.enabled[zone_id] = enabled
        self._save()
        self.async_schedule_evaluate(delay=0)

    @callback
    def set_control(self, enabled: bool) -> None:
        self.control_enabled = enabled
        self._save()
        if not enabled:
            # Hand the house back as it was: an AC HeatWise switched on would
            # otherwise keep heating at its boosted setpoint with nobody in charge.
            self.hass.async_create_task(self.async_release_acs())
            self.hass.async_create_task(self.async_apply_fallback())
        self.async_schedule_evaluate(delay=0)

    async def async_release_acs(self, only: set[str] | None = None) -> None:
        """Turn off the air conditioners HeatWise switched on and forget them."""
        for entity_id in sorted(only if only is not None else self.ac_owned):
            state = self._state(entity_id)
            if state is not None and state.state not in ("off", STATE_UNAVAILABLE, STATE_UNKNOWN):
                self._last_sent[entity_id] = (0.0, dt_util.utcnow())
                await self._call("climate", "turn_off", {ATTR_ENTITY_ID: entity_id})
            self.ac_owned.discard(entity_id)
        self._save()

    @callback
    def set_use_ac(self, enabled: bool) -> None:
        self.use_ac = enabled
        self._save()
        self.async_schedule_evaluate(delay=0)

    def preset_of(self, zone_id: str) -> str:
        preset, until = self.presets.get(zone_id, (engine.PRESET_SCHEDULE, None))
        if until and dt_util.parse_datetime(until) <= dt_util.utcnow():
            self.presets.pop(zone_id, None)
            return engine.PRESET_SCHEDULE
        return preset

    def override_of(self, zone_id: str) -> tuple[float, str] | None:
        override = self.overrides.get(zone_id)
        if override is None:
            return None
        until = dt_util.parse_datetime(override[1])
        if until is None or until <= dt_util.utcnow():
            self.overrides.pop(zone_id, None)
            return None
        return override

    # ---------------------------------------------------------------- snapshot
    def _state(self, entity_id: str | None) -> State | None:
        return self.hass.states.get(entity_id) if entity_id else None

    def _temp(self, state: State | None, attribute: str | None = None) -> float | None:
        return _temp(self.hass, state, attribute)

    def _outdoor(self) -> float | None:
        eid = self.config.get(CONF_OUTDOOR)
        if not eid:
            return None
        state = self._state(eid)
        if eid.startswith("weather."):
            return self._temp(state, "temperature")
        return self._temp(state)

    def _price(self, entity_key: str, value_key: str) -> float | None:
        value = _float(self._state(self.config.get(entity_key)))
        if value is None and self.config.get(value_key) is not None:
            value = float(self.config[value_key])
        return value

    def day_off(self) -> bool | None:
        """Weekend or holiday by the workday sensor (None: no workday sensor)."""
        if not self.config.get(CONF_WORKDAY):
            return None
        return self._offday()

    def _offday(self) -> bool:
        """The workday sensor says today is a weekend day or a holiday."""
        state = self._state(self.config.get(CONF_WORKDAY))
        return state is not None and state.state == "off"

    def house_schedule(self) -> str | None:
        """The house schedule in use today: the day-off one on weekends and holidays."""
        c = self.config
        if c.get(CONF_SCHEDULE_OFFDAY) and self._offday():
            return c[CONF_SCHEDULE_OFFDAY]
        return c.get(CONF_SCHEDULE)

    def zone_schedule(self, zone: dict[str, Any]) -> str | None:
        """A zone's own schedule in use today (None: it follows the house)."""
        if zone.get(CONF_SCHEDULE_OFFDAY) and self._offday():
            return zone[CONF_SCHEDULE_OFFDAY]
        return zone.get(CONF_SCHEDULE)

    def _nearby(self) -> bool:
        """Nobody home, but someone's distance to home is within the nearby limit."""
        return self._near(self.config.get(CONF_ARRIVAL_SENSORS, []), self.anyone_home)

    def _near(self, sensors: list[str], anyone_home: bool | None) -> bool:
        limit = float(self.config.get(CONF_NEARBY_KM, DEFAULT_NEARBY_KM) or 0)
        if limit <= 0 or anyone_home is not False:
            return False
        for eid in sensors:
            state = self._state(eid)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            km = ArrivalWatcher.to_km(state.state, state.attributes.get("unit_of_measurement"))
            if km is not None and km <= limit:
                return True
        return False

    def _schedule_on(self, entity_id: str | None) -> bool | None:
        state = self._state(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state.state == STATE_ON

    def _windows_open(self, entity_ids: list[str]) -> bool:
        now = dt_util.utcnow()
        for eid in entity_ids:
            state = self._state(eid)
            if state is not None and state.state == STATE_ON:
                if (now - state.last_changed).total_seconds() >= WINDOW_DELAY_SECONDS:
                    return True
        return False

    def _presence(self) -> bool | None:
        home = self._people_home(self.config.get(CONF_PERSONS, []), self._departed_at)
        if home is True:
            self._departed_at = None
        return home

    def _people_home(self, persons: list[str], departed_at: datetime | None) -> bool | None:
        """True while one of them is home or left less than the away delay ago."""
        if not persons:
            return None
        states = [self._state(p) for p in persons]
        known = [s for s in states if s is not None and s.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)]
        if not known:
            return None
        if any(s.state == "home" for s in known):
            return True
        if departed_at is None:
            return False
        delay = timedelta(minutes=int(self.config.get(CONF_AWAY_DELAY, DEFAULT_AWAY_DELAY)))
        return dt_util.utcnow() - departed_at < delay

    def _zone_presence(self, zone: dict[str, Any]) -> engine.Presence | None:
        """Presence of the people linked to a room (None: the room follows the house)."""
        persons = zone.get(CONF_PERSONS, [])
        zid = zone[CONF_ZONE_ID]
        if not persons:
            self.zone_home.pop(zid, None)
            self.zone_arrival.pop(zid, None)
            return None
        home = self._people_home(persons, self._zone_departed_at.get(zid))
        self.zone_home[zid] = home
        if home is None:
            # no linked people, or none of them reports yet: the house decides
            self.zone_arrival.pop(zid, None)
            return None
        if home is True:
            self._zone_departed_at.pop(zid, None)
        sensors = zone.get(CONF_ARRIVAL_SENSORS, [])
        watcher = self.zone_arrival.setdefault(zid, ArrivalWatcher())
        since = self._zone_empty_since.get(zid)
        new_since, long_away = self._long_away(since, home)
        if new_since != since:
            if new_since is None:
                self._zone_empty_since.pop(zid, None)
            else:
                self._zone_empty_since[zid] = new_since
            self._save()
        return engine.Presence(
            anyone_home=home,
            arriving=self._watch_arrival(watcher, sensors, home),
            nearby=self._near(sensors, home),
            long_away_temp=long_away,
        )

    def people_status(self, zone_id: str = HOUSE_ZONE_ID) -> list[dict[str, Any]]:
        """The people of the house or of a room, each home, arriving, nearby, away or unknown."""
        if zone_id == HOUSE_ZONE_ID:
            source: dict[str, Any] = self.config
            watcher: ArrivalWatcher | None = self.arrival
        else:
            source = self._zone(zone_id) or {}
            watcher = self.zone_arrival.get(zone_id)
        persons = list(source.get(CONF_PERSONS, []))
        sensors = list(source.get(CONF_ARRIVAL_SENSORS, []))
        nearby_km = float(self.config.get(CONF_NEARBY_KM, DEFAULT_NEARBY_KM) or 0)
        arriving_sensor = watcher.who if watcher is not None and watcher.until is not None else None
        people: list[dict[str, Any]] = []
        for person in persons:
            state = self._state(person)
            name = state.attributes.get("friendly_name") if state is not None else None
            sensor = distance_sensor_for(person, name, sensors, persons)
            km = None
            dist = self._state(sensor)
            if dist is not None and dist.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                km = ArrivalWatcher.to_km(dist.state, dist.attributes.get("unit_of_measurement"))
            arriving = arriving_sensor is not None and (
                arriving_sensor == sensor or (sensor is None and len(persons) == 1)
            )
            status = person_status(state.state if state is not None else None, km, nearby_km, arriving)
            place = state.state if state is not None and status in ("away", "nearby", "arriving") else None
            people.append({
                "entity": person,
                "name": name or person,
                "status": status,
                "km": round(km, 1) if km is not None and status != "home" else None,
                # a named zone (e.g. "Work"); not_home says nothing more than away
                "place": place if place and place != "not_home" else None,
            })
        return people

    def room_temperature(self, zone_id: str) -> float | None:
        if zone_id == HOUSE_ZONE_ID:
            value = self._temp(self._state(self.config.get(CONF_HOUSE_SENSOR)))
            if value is None:
                value = self._temp(self._state(self.config.get(CONF_BOILER)), "current_temperature")
            return value
        zone = self._zone(zone_id)
        if zone is None:
            return None
        value = self._temp(self._state(zone.get(CONF_ZONE_SENSOR)))
        if value is not None:
            return value
        readings = [
            self._temp(self._state(eid), "current_temperature")
            for eid in zone.get(CONF_ZONE_TRVS, []) + zone.get(CONF_ZONE_ACS, [])
        ]
        readings = [r for r in readings if r is not None]
        return round(sum(readings) / len(readings), 2) if readings else None

    def _wall_temperature(self, zone_id: str) -> float | None:
        """A room reading that can show a window: a room sensor or the wall thermostat.

        Valves and ACs measure next to themselves and cool down fast when they stop,
        so their own readings are never used to guess a window.
        """
        if zone_id == HOUSE_ZONE_ID:
            value = self._temp(self._state(self.config.get(CONF_HOUSE_SENSOR)))
            if value is None:
                value = self._temp(self._state(self.config.get(CONF_BOILER)), "current_temperature")
            return value
        zone = self._zone(zone_id) or {}
        return self._temp(self._state(zone.get(CONF_ZONE_SENSOR)))

    def _window_detected(self, zone_id: str) -> bool:
        c = self.config
        if not c.get(CONF_WINDOW_DETECT, True):
            self.window_detector.forget(zone_id)
            return False
        return self.window_detector.update(
            zone_id,
            self._wall_temperature(zone_id),
            dt_util.utcnow(),
            float(c.get(CONF_WINDOW_DROP, DEFAULT_WINDOW_DROP)),
            float(c.get(CONF_WINDOW_DROP_MINUTES, DEFAULT_WINDOW_DROP_MINUTES)),
            float(c.get(CONF_WINDOW_HOLD, DEFAULT_WINDOW_HOLD)),
        )

    def _zone(self, zone_id: str) -> dict[str, Any] | None:
        for zone in self.zones:
            if zone[CONF_ZONE_ID] == zone_id:
                return zone
        return None

    def _ac_flags(self, zone: dict[str, Any]) -> tuple[bool, bool]:
        """(ours running, user controlled) for the ACs of a zone."""
        ours = False
        user = False
        now = dt_util.utcnow()
        for eid in zone.get(CONF_ZONE_ACS, []):
            state = self._state(eid)
            blocked = self.ac_blocked.get(eid)
            if blocked:
                until = dt_util.parse_datetime(blocked)
                if until and until > now:
                    user = True
                else:
                    self.ac_blocked.pop(eid, None)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            if state.state != "off":
                if eid in self.ac_owned:
                    ours = True
                else:
                    user = True
            elif eid in self.ac_owned and not self._recently_sent(eid, None):
                self.ac_owned.discard(eid)
        return ours, user

    def _hybrid(self) -> engine.HybridConfig:
        c = self.config
        mode = c.get(CONF_HYBRID_MODE, engine.HYBRID_AUTO)
        if not self.use_ac:
            mode = engine.HYBRID_BOILER
        return engine.HybridConfig(
            mode=mode,
            ac_threshold=float(c.get(CONF_AC_THRESHOLD, DEFAULT_AC_THRESHOLD)),
            ac_min_outdoor=float(c.get(CONF_AC_MIN_OUTDOOR, DEFAULT_AC_MIN_OUTDOOR)),
            ac_offset=float(c.get(CONF_AC_OFFSET, DEFAULT_AC_OFFSET)),
            gas_price=self._price(CONF_GAS_PRICE_ENTITY, CONF_GAS_PRICE),
            electricity_price=self.electricity_price_kwh,
            boiler_efficiency=self.equipment.boiler_efficiency,
            cop_at_7=self.equipment.cop_at_7,
            ac_hyst_on=float(c.get(CONF_AC_START_BELOW, DEFAULT_AC_START_BELOW)),
            ac_hyst_off=float(c.get(CONF_AC_STOP_ABOVE, DEFAULT_AC_STOP_ABOVE)),
            valve_ceiling=(
                float(c[CONF_VALVE_CEILING]) if c.get(CONF_VALVE_CEILING) is not None else None
            ),
            boiler_while_ac=(
                float(c[CONF_BOILER_WHILE_AC]) if c.get(CONF_BOILER_WHILE_AC) is not None else None
            ),
        )

    def _zone_state(
        self,
        zone_id: str,
        schedule: str | None,
        windows: list[str],
        preheat_schedule: str | None = None,
        comfort: float | None = None,
        humidity: str | None = None,
    ) -> engine.ZoneState:
        override = self.override_of(zone_id)
        room = self.room_temperature(zone_id)
        preheat_temp = self._preheat_temp(preheat_schedule or schedule, comfort)
        preheat = self._preheat(zone_id, preheat_schedule or schedule, room, preheat_temp)
        self.preheating[zone_id] = preheat
        coast = self._coast(zone_id, preheat_schedule or schedule, room, comfort)
        self.coasting[zone_id] = coast
        detected = self._window_detected(zone_id)
        self.windows_detected[zone_id] = detected
        return engine.ZoneState(
            room_temp=room,
            schedule_on=self._schedule_on(schedule),
            window_open=self._windows_open(windows),
            window_detected=detected,
            preset=self.preset_of(zone_id),
            override_temp=override[0] if override else None,
            enabled=self.enabled.get(zone_id, True),
            preheat=preheat,
            preheat_temp=preheat_temp,
            coast=coast,
            min_temp=self._mould_floor(zone_id, humidity, room),
        )

    def _period_end(self, schedule: str | None) -> datetime:
        """When the current schedule period ends (local midnight without a schedule)."""
        state = self._state(schedule)
        if state is not None:
            next_event = state.attributes.get("next_event")
            if isinstance(next_event, str):
                next_event = dt_util.parse_datetime(next_event)
            if isinstance(next_event, datetime):
                return dt_util.as_utc(next_event)
        midnight = dt_util.start_of_local_day() + timedelta(days=1)
        return dt_util.as_utc(midnight)

    def _ac_done_now(self, zone_id: str) -> bool:
        if not self.config.get(CONF_AC_ONCE, False):
            self._ac_done.clear()
            return False
        until = self._ac_done.get(zone_id)
        if until is not None and dt_util.utcnow() < until:
            return True
        if until is not None:
            del self._ac_done[zone_id]
            self._save()
        return False

    def _note_ac_done(self, plan: engine.Plan, states: dict[str, engine.ZoneState]) -> None:
        """An AC switched off because its room reached the target: done until the period ends."""
        if not self.config.get(CONF_AC_ONCE, False):
            return
        for zone in self.zones:
            zid = zone[CONF_ZONE_ID]
            zp, st = plan.zones.get(zid), states.get(zid)
            if not zone.get(CONF_ZONE_ACS) or zp is None or st is None or zid in self._ac_done:
                continue
            reached = st.room_temp is not None and st.room_temp >= zp.target
            if st.ac_ours_running and zp.ac_action == engine.AC_OFF and reached and plan.source == engine.SOURCE_AC:
                self._ac_done[zid] = self._period_end(self.zone_schedule(zone) or self.house_schedule())
                self._save()

    def _comfort_ending(self, schedule: str | None) -> bool:
        """True when a schedule that is on turns off within a few minutes."""
        state = self._state(schedule)
        if state is None or state.state != "on":
            return False
        next_event = state.attributes.get("next_event")
        if isinstance(next_event, str):
            next_event = dt_util.parse_datetime(next_event)
        if not isinstance(next_event, datetime):
            return False
        left = dt_util.as_utc(next_event) - dt_util.utcnow()
        return timedelta(0) <= left <= timedelta(minutes=AC_NO_START_MINUTES)

    def _mould_floor(self, zone_id: str, sensor: str | None, room: float | None) -> float | None:
        """Keep a damp room warm: after hours of high humidity, never below a floor.

        A room heated only by air conditioners just gets the message: keeping it
        warm would mean running an AC at night. A room that is cold and damp
        (but under the humidity limit) also just gets the message.
        """
        zone = self._zone(zone_id) if zone_id != HOUSE_ZONE_ID else None
        alert_only = bool(zone and zone.get(CONF_ZONE_ACS) and not zone.get(CONF_ZONE_TRVS))
        reason = self._check_damp(zone_id, self.zone_name(zone_id), sensor, room, alert_only)
        if reason != "humid" or alert_only:
            return None
        return float(self.config.get(CONF_MOULD_TEMP, DEFAULT_MOULD_TEMP))

    def _forget_damp(self, key: str) -> None:
        had = self._humid_since.pop(key, None), self.mould_risk.pop(key, None)
        self.mould_reason.pop(key, None)
        self.humidity_view.pop(key, None)
        if any(had):
            self._save()

    def _check_damp(
        self, key: str, name: str, sensor: str | None, temp: float | None, alert_only: bool
    ) -> str | None:
        """Follow how long a room stays damp; warn once when it is too long.

        Returns the reason of a mould risk ("humid" or "cold"), None without one.
        """
        if not sensor or not self.config.get(CONF_MOULD, True):
            self._forget_damp(key)
            return None
        rh = _float(self._state(sensor))
        limit = float(self.config.get(CONF_MOULD_RH, DEFAULT_MOULD_RH))
        hours = float(self.config.get(CONF_MOULD_HOURS, DEFAULT_MOULD_HOURS))
        cold = float(self.config.get(CONF_MOULD_COLD, DEFAULT_MOULD_COLD))
        floor = float(self.config.get(CONF_MOULD_TEMP, DEFAULT_MOULD_TEMP))
        now = dt_util.utcnow()
        was = self.mould_reason.get(key) if key in self._humid_since else None
        reason = damp_reason(temp, rh, limit, cold, was)
        if reason is None:
            if self._humid_since.pop(key, None) or self.mould_risk.get(key):
                self._save()
            self.mould_risk[key] = False
            self.mould_reason.pop(key, None)
        else:
            if key not in self._humid_since:
                self._humid_since[key] = now
                self._save()
            if reason != self.mould_reason.get(key):
                self.mould_reason[key] = reason
                self._save()
            since = self._humid_since[key]
            if not self.mould_risk.get(key) and now - since >= timedelta(hours=hours) and rh is not None:
                self.mould_risk[key] = True
                self._save()
                advice = airing_advice(
                    self.language, temp, rh, self._outdoor(),
                    _float(self._state(self.config.get(CONF_OUTDOOR_HUMIDITY))), VENT_MIN_DIFF,
                )
                if reason == "cold":
                    text = notify_text(
                        "mould_cold", self.language, zone=name, hours=f"{hours:g}", rh=round(rh),
                        temp_now=self.format_temp(temp) if temp is not None else "?", advice=advice,
                    )
                else:
                    text = notify_text(
                        "mould_alert" if alert_only else "mould",
                        self.language, rh=round(rh), zone=name, hours=f"{hours:g}",
                        temp=self.format_temp(floor), advice=advice,
                    )
                self.hass.async_create_task(
                    self.notify(
                        notify_text("mould_title", self.language),
                        text,
                        self.config.get(CONF_NOTIFY_WINDOW_TARGETS, []),
                    )
                )
        since = self._humid_since.get(key)
        self.humidity_view[key] = {
            "name": name,
            "humidity": rh,
            "temperature": temp,
            "dew_point": round(dew_point(temp, rh), 1) if temp is not None and rh is not None else None,
            "damp": reason,
            "damp_hours": round((now - since).total_seconds() / 3600, 1) if since else 0.0,
            "risk": bool(self.mould_risk.get(key)),
        }
        return reason if self.mould_risk.get(key) else None

    def watched_rooms(self) -> list[tuple[str, str, str | None]]:
        """Rooms HeatWise only watches for damp: (humidity sensor, room name, temperature sensor).

        The name is the area of the sensor (or its device), the temperature
        sensor is the one on the same device.
        """
        if self._watched is not None:
            return self._watched
        zone_sensors = {z.get(CONF_ZONE_HUMIDITY) for z in self.zones} | {self.config.get(CONF_HOUSE_HUMIDITY)}
        ent_reg = er.async_get(self.hass)
        dev_reg = dr.async_get(self.hass)
        area_reg = ar.async_get(self.hass)
        rooms: list[tuple[str, str, str | None]] = []
        for eid in self.config.get(CONF_HUMIDITY_WATCH, []):
            if eid in zone_sensors:
                continue
            entry = ent_reg.async_get(eid)
            device = dev_reg.async_get(entry.device_id) if entry and entry.device_id else None
            area_id = (entry.area_id if entry else None) or (device.area_id if device else None)
            area = area_reg.async_get_area(area_id) if area_id else None
            state = self.hass.states.get(eid)
            name = (
                (area.name if area else None)
                or (device and (device.name_by_user or device.name))
                or (state.attributes.get("friendly_name") if state else None)
                or eid
            )
            temp_eid = None
            if device is not None:
                for other in er.async_entries_for_device(ent_reg, device.id):
                    if other.domain == "sensor" and (
                        other.device_class or other.original_device_class
                    ) == "temperature":
                        temp_eid = other.entity_id
                        break
            rooms.append((eid, name, temp_eid))
        self._watched = rooms
        return rooms

    @callback
    def _check_watched(self) -> None:
        """Rooms that HeatWise does not heat, such as a kitchen or a bathroom."""
        keys = set()
        for eid, name, temp_eid in self.watched_rooms():
            key = WATCH_PREFIX + eid
            keys.add(key)
            self._check_damp(key, name, eid, self._temp(self._state(temp_eid)), True)
        for key in [k for k in self._humid_since if k.startswith(WATCH_PREFIX) and k not in keys]:
            self._forget_damp(key)
        for key in [k for k in self.humidity_view if k.startswith(WATCH_PREFIX) and k not in keys]:
            self.humidity_view.pop(key, None)

    def mould_risk_names(self) -> list[str]:
        return [v["name"] for k, v in self.humidity_view.items() if v.get("risk")]

    # ------------------------------------------------------------ smart start
    def heat_rate(self, zone_id: str, outdoor: float | None = None) -> float:
        """How fast a zone warms up (°C/h), at ``outdoor`` °C when known (plain rate)."""
        if zone_id not in self.heat_rates and HOUSE_ZONE_ID in self.heat_rates:
            zone_id = HOUSE_ZONE_ID
        base = self.heat_rates.get(zone_id) or DEFAULT_HEAT_RATE
        return rate_for(self.heat_samples.get(zone_id), outdoor, base)

    def model(self, zone_id: str) -> RoomModel:
        """The learned model of a room; a room without one borrows the house's heating strength."""
        own = self.models.get(zone_id)
        if own is not None and own.gain is not None:
            return own
        house = self.models.get(HOUSE_ZONE_ID)
        if own is None:
            return RoomModel(gain=house.gain, lag=house.lag) if house else RoomModel()
        if house is not None and house.gain is not None:
            return RoomModel(gain=house.gain, lag=own.lag if own.lag is not None else house.lag,
                             factor=own.factor, warmups=own.warmups)
        return own

    def _outdoor_between(self, start: datetime, end: datetime) -> float | None:
        """Mean forecast temperature from ``start`` to ``end``, or the outdoor reading."""
        hours = (end - start).total_seconds() / 3600
        temps = forecast_window(self.forecast, start, hours) if self.forecast and hours > 0 else []
        return mean_outdoor(temps, self._outdoor_at(end))

    def warmup_minutes(
        self, zone_id: str, room: float, target: float, outdoor: float | None
    ) -> float:
        """Minutes the heating needs to bring a room from ``room`` to ``target``.

        The thermal model once learned (it follows the outdoor temperature and the
        dead time of the radiators), a plain learned rate until then.
        """
        model = self.model(zone_id)
        minutes = warmup_minutes(room, target, outdoor, self.cool_rate(zone_id), model)
        if minutes is None:
            minutes = linear_minutes(room, target, self.heat_rate(zone_id, outdoor), model.factor)
        return minutes

    def warmup_estimate(self, zone_id: str, degrees: float) -> int | None:
        """Minutes to warm a room by ``degrees`` from now (for display), None when unknown."""
        room = self.room_temperature(zone_id)
        if room is None:
            return None
        minutes = self.warmup_minutes(zone_id, room, room + degrees, self._outdoor())
        return None if math.isinf(minutes) else round(minutes)

    def _preheat_temp(self, schedule: str | None, comfort: float | None) -> float | None:
        """The temperature a room should have when its schedule turns on.

        Comfort, or the morning temperature when the schedule turns on inside the
        morning window: warming to full comfort first would heat above it at night.
        """
        state = self._state(schedule)
        if comfort is None or state is None:
            return comfort
        at = None  # already on: what holds now
        if state.state == "off":
            at = state.attributes.get("next_event")
            if isinstance(at, str):
                at = dt_util.parse_datetime(at)
            if not isinstance(at, datetime):
                return comfort
        morning = self._window_temp(CONF_MORNING_TEMP, CONF_MORNING_START, CONF_MORNING_END,
                                    DEFAULT_MORNING_START, DEFAULT_MORNING_END, at)
        return comfort if morning is None else min(comfort, morning)

    def _preheat(
        self, zone_id: str, schedule: str | None, room: float | None, comfort: float | None
    ) -> bool:
        """Start comfort early so the room is warm when the schedule turns on."""
        if not self.config.get(CONF_PREHEAT, True) or comfort is None or room is None:
            return False
        zone = self._zone(zone_id) if zone_id != HOUSE_ZONE_ID else None
        if zone and zone.get(CONF_ZONE_ACS) and not zone.get(CONF_ZONE_TRVS):
            # Air conditioners warm a room in minutes and are loud: never start one
            # early (e.g. in a bedroom at 4 in the morning), only at the schedule.
            # A room that also has a radiator valve is warmed early by the radiator.
            return False
        state = self._state(schedule)
        if state is None or state.state != "off":
            if state is not None and state.state == "on":
                self._preheat_result(zone_id, room, comfort)
            self._preheat_until.pop(zone_id, None)
            self._preheat_info.pop(zone_id, None)
            return False
        next_event = state.attributes.get("next_event")
        if isinstance(next_event, str):
            next_event = dt_util.parse_datetime(next_event)
        if not isinstance(next_event, datetime):
            return False
        next_on = dt_util.as_utc(next_event)
        now = dt_util.utcnow()
        # Once started, keep warming until the schedule turns on: stopping as soon as
        # the room touches comfort made the target jump comfort/eco every few minutes.
        if self._preheat_until.get(zone_id) == next_on and now < next_on:
            info = self._preheat_info.setdefault(zone_id, {"reached": None, "capped": False})
            if info["reached"] is None and room >= comfort - 0.1:
                info["reached"] = now
            return True
        self._preheat_until.pop(zone_id, None)
        self._preheat_info.pop(zone_id, None)
        minutes_left = (next_on - now).total_seconds() / 60
        if minutes_left <= 0 or comfort <= room:
            return False
        max_minutes = float(self.config.get(CONF_PREHEAT_MAX, DEFAULT_PREHEAT_MAX))
        needed = self.warmup_minutes(zone_id, room, comfort, self._outdoor_between(now, next_on))
        due = minutes_left <= min(needed, max_minutes)
        if due:
            self._preheat_until[zone_id] = next_on
            self._preheat_info[zone_id] = {"reached": None, "capped": needed >= max_minutes}
            _LOGGER.debug("HeatWise %s: warming up early, about %.0f min needed",
                          self.zone_name(zone_id), min(needed, 9999))
        return due

    def _preheat_result(self, zone_id: str, room: float, comfort: float) -> None:
        """When comfort starts after a warm-up, learn whether it began too late or too early."""
        next_on = self._preheat_until.get(zone_id)
        info = self._preheat_info.get(zone_id)
        if next_on is None or info is None:
            return
        shortfall = comfort - room
        if info.get("capped") and shortfall > 0:
            return  # it started as early as allowed: a later start was not the problem
        reached = info.get("reached")
        early = (next_on - reached).total_seconds() / 60 if reached else None
        model = self.models.setdefault(zone_id, RoomModel())
        factor = adjust_factor(model.factor, shortfall, early)
        if factor != model.factor:
            _LOGGER.info(
                "HeatWise %s: preheat %s, correction %.2f -> %.2f", self.zone_name(zone_id),
                "late" if shortfall > 0.3 else "early", model.factor, factor,
            )
            model.factor = factor
            self._save()

    def _coast(
        self, zone_id: str, schedule: str | None, room: float | None, comfort: float | None
    ) -> bool:
        """Stop heating before comfort ends when the room will stay warm enough anyway."""
        if not self.config.get(CONF_COAST, True) or comfort is None or room is None:
            self._coast_until.pop(zone_id, None)
            return False
        state = self._state(schedule)
        if state is None or state.state != "on":
            self._coast_until.pop(zone_id, None)
            self._coast_cancelled.pop(zone_id, None)
            return False
        next_event = state.attributes.get("next_event")
        if isinstance(next_event, str):
            next_event = dt_util.parse_datetime(next_event)
        if not isinstance(next_event, datetime):
            return False
        comfort_end = dt_util.as_utc(next_event)
        now = dt_util.utcnow()
        margin = float(self.config.get(CONF_COAST_MARGIN, DEFAULT_COAST_MARGIN))
        if self._coast_cancelled.get(zone_id) == comfort_end:
            return False
        if self._coast_until.get(zone_id) == comfort_end and now < comfort_end:
            # Keep coasting (no comfort/eco flapping), unless the room cools faster
            # than expected: then heat again until the end of this period.
            if room >= comfort - margin - COOL_COMFORT_SLACK:
                return True
            self._coast_until.pop(zone_id, None)
            self._coast_cancelled[zone_id] = comfort_end
            _LOGGER.info("HeatWise %s cooled faster than expected: heating again", self.zone_name(zone_id))
            return False
        self._coast_until.pop(zone_id, None)
        due = coast_due(
            comfort_end,
            now,
            room,
            comfort,
            self._outdoor_between(now, comfort_end),
            self.cool_rate(zone_id),
            float(self.config.get(CONF_COAST_MAX, DEFAULT_COAST_MAX)),
            margin,
        )
        if due:
            self._coast_until[zone_id] = comfort_end
        return due

    def cool_rate(self, zone_id: str) -> float | None:
        """Learned cooling constant (per hour) of a zone, or of the house."""
        return self.cool_rates.get(zone_id) or self.cool_rates.get(HOUSE_ZONE_ID)

    @callback
    def _learn_cool(self, zone_id: str, state: engine.ZoneState) -> None:
        """Measure how fast a zone cools down while nothing heats it."""
        driver = self._state(self._heat_driver(zone_id))
        room = state.room_temp
        outdoor = self._outdoor()
        target = self._temp(driver, ATTR_TEMPERATURE)
        zone = self._zone(zone_id) if zone_id != HOUSE_ZONE_ID else None
        ac_on = any(
            (s := self._state(eid)) is not None and s.state not in ("off", "unavailable", "unknown")
            for eid in (zone or {}).get(CONF_ZONE_ACS, [])
        )
        idle = (
            driver is not None
            and room is not None
            and outdoor is not None
            and not state.window_open
            and not state.window_detected
            and not ac_on
            and (driver.state == "off" or (target is not None and target <= room - 0.5))
        )
        now = dt_util.utcnow()
        session = self._cool_sessions.get(zone_id)
        if session is not None:
            started, start_temp, out_sum, out_n, last_at, last_room = session
            if idle and room > start_temp:
                # still warming from the radiators after the heat stopped: start from the peak
                self._cool_sessions[zone_id] = (now, room, outdoor, 1, now, room)
                return
            if idle and (now - started).total_seconds() / 3600 < COOL_MAX_HOURS:
                self._cool_sessions[zone_id] = (started, start_temp, out_sum + outdoor, out_n + 1, now, room)
                return
            self._cool_sessions.pop(zone_id, None)
            # measured up to the last idle reading: a window or the heating that ended
            # the cool-down must not count in it
            hours = (last_at - started).total_seconds() / 3600
            k = cool_rate(self.cool_rates.get(zone_id), start_temp, last_room, out_sum / out_n, hours)
            if k is not None:
                self.cool_rates[zone_id] = k
                _LOGGER.info("HeatWise learned %s cools with k=%.4f/h", self.zone_name(zone_id), k)
                self._save()
            return
        if idle:
            self._cool_sessions[zone_id] = (now, room, outdoor, 1, now, room)

    def _heat_driver(self, zone_id: str) -> str | None:
        """The device whose target drives the heating of a zone (for learning)."""
        if zone_id == HOUSE_ZONE_ID:
            return self.config.get(CONF_BOILER)
        zone = self._zone(zone_id) or {}
        devices = zone.get(CONF_ZONE_TRVS, []) + zone.get(CONF_ZONE_ACS, [])
        return devices[0] if devices else None

    def _learning_target(self, zone_id: str, driver: State | None) -> float | None:
        """The temperature a room is being warmed to.

        While HeatWise is in charge that is its own target for the room: a valve's
        setpoint is higher (the boost that opens it, its calibration offset) and an
        AC's too (its offset), so the room never reaches the device setpoint and a
        warm-up measured against it would never end. Only observing, the device's
        own setpoint is all there is.
        """
        plan = self.plan
        if self.control_enabled and plan is not None:
            if zone_id == HOUSE_ZONE_ID:
                if plan.house_target is not None:
                    # pushed above it for a valve room, or held below it while the ACs heat
                    return min(plan.house_target, plan.boiler_target)
            elif (zp := plan.zones.get(zone_id)) is not None:
                return zp.target
        return self._temp(driver, ATTR_TEMPERATURE)

    @callback
    def _learn_heat(self, zone_id: str) -> None:
        """Measure how fast a zone warms up after its target is raised.

        Learns the plain rate (°C/h), the dead time until the room starts to warm,
        and, once the room's cooling is known, the heating strength of the model.
        """
        state = self._state(self._heat_driver(zone_id))
        room = self.room_temperature(zone_id)
        target = self._learning_target(zone_id, state)
        active = (
            state is not None
            and state.state in ("heat", "heat_cool", "auto")
            and target is not None
            and room is not None
        )
        now = dt_util.utcnow()
        session = self._heat_sessions.get(zone_id)
        if session is None:
            if active and target - room >= 0.8:
                session = HeatSession(now, room, target)
                session.add_outdoor(self._outdoor())
                self._heat_sessions[zone_id] = session
            return
        hours = (now - session.started).total_seconds() / 3600
        if not active or target < session.target - 0.01 or hours > HEAT_SESSION_MAX_HOURS:
            self._heat_sessions.pop(zone_id, None)
            return
        session.add_outdoor(self._outdoor())
        if session.moved_at is None and room >= session.start_temp + LAG_RISE:
            session.moved_at = now
            session.moved_temp = room
        if room < session.target - 0.1:
            return
        self._heat_sessions.pop(zone_id, None)
        gain_c = room - session.start_temp
        raw = learn_rate(None, gain_c, hours)
        rate = learn_rate(self.heat_rates.get(zone_id), gain_c, hours)
        if rate is None or raw is None:
            return
        self.heat_rates[zone_id] = rate
        self.heat_samples[zone_id] = add_sample(self.heat_samples.get(zone_id), session.outdoor, raw)
        model = self.models.setdefault(zone_id, RoomModel())
        model.warmups += 1
        if session.moved_at is not None:
            lag_minutes = (session.moved_at - session.started).total_seconds() / 60
            # the time to gain the first LAG_RISE °C at the plain rate is not dead time
            lag_minutes -= LAG_RISE / max(raw, 0.1) * 60
            lag = learn_lag(model.lag, max(lag_minutes, 0.0))
            if lag is not None:
                model.lag = lag
        k = self.cool_rate(zone_id)
        if k and session.outdoor is not None:
            start_at = session.moved_at or session.started
            start_temp = session.moved_temp if session.moved_temp is not None else session.start_temp
            gain = learn_gain(
                model.gain, start_temp, room, session.outdoor,
                (now - start_at).total_seconds() / 3600, k,
            )
            if gain is not None:
                model.gain = gain
        _LOGGER.info(
            "HeatWise learned %s warms up %.2f °C/h (strength %s °C/h, dead time %s min)",
            self.zone_name(zone_id), rate, model.gain, model.lag,
        )
        self._save()

    # ---------------------------------------------------------------- forecast
    def _weather_entity(self) -> str | None:
        eid = self.config.get(CONF_WEATHER)
        if eid:
            return eid
        outdoor = self.config.get(CONF_OUTDOOR)
        return outdoor if outdoor and outdoor.startswith("weather.") else None

    async def _refresh_forecast(self) -> None:
        """Fetch the hourly forecast every half hour (kept on failure for a while)."""
        eid = self._weather_entity()
        now = dt_util.utcnow()
        if not eid:
            self.forecast = []
            return
        if self._forecast_at is not None and now - self._forecast_at < timedelta(minutes=FORECAST_REFRESH_MINUTES):
            return
        self._forecast_at = now
        try:
            answer = await self.hass.services.async_call(
                "weather",
                "get_forecasts",
                {"entity_id": eid, "type": "hourly"},
                blocking=True,
                return_response=True,
            )
        except Exception as err:  # noqa: BLE001 - a missing forecast must never stop the heating
            # keep the last forecast: only its coming hours are ever used
            _LOGGER.debug("HeatWise %s: no forecast from %s: %s", self.name, eid, err)
            return
        items = (answer or {}).get(eid, {}).get("forecast") if isinstance(answer, dict) else None
        weather = self._state(eid)
        unit = (weather.attributes.get("temperature_unit") if weather else None) or ha_unit(self.hass)
        self.forecast = [(when, to_celsius(temp, unit)) for when, temp in parse_forecast(items)]

    def _outdoor_at(self, when: datetime) -> float | None:
        """Forecast temperature at a time, or the outdoor reading now."""
        value = forecast_at(self.forecast, when) if self.forecast else None
        return value if value is not None else self._outdoor()

    def _outdoor_ahead(self) -> tuple[float | None, float | None]:
        """Mean and lowest forecast temperature of the next hours."""
        hours = float(self.config.get(CONF_FORECAST_HOURS, DEFAULT_FORECAST_HOURS))
        if not self.forecast or hours <= 0:
            return None, None
        temps = forecast_window(self.forecast, dt_util.utcnow(), hours)
        if not temps:
            return None, None
        return round(sum(temps) / len(temps), 1), min(temps)

    def _long_away_temp(self) -> float | None:
        """The deeper setback once nobody has been home for long (None: not yet / off)."""
        since, temp = self._long_away(self._empty_since, self.anyone_home)
        if since != self._empty_since:
            self._empty_since = since
            self._save()
        return temp

    def _long_away(self, since: datetime | None, anyone_home: bool | None) -> tuple[datetime | None, float | None]:
        """(since when nobody has been home, the deeper setback once that is long enough)."""
        now = dt_util.utcnow()
        if anyone_home is not False:
            return None, None
        if since is None:
            since = now
        hours = float(self.config.get(CONF_LONG_AWAY_HOURS, DEFAULT_LONG_AWAY_HOURS) or 0)
        if hours <= 0 or now - since < timedelta(hours=hours):
            return since, None
        return since, float(self.config.get(CONF_LONG_AWAY_TEMP, DEFAULT_LONG_AWAY_TEMP))

    def _arriving(self) -> bool:
        return self._watch_arrival(self.arrival, self.config.get(CONF_ARRIVAL_SENSORS, []), self.anyone_home)

    def _watch_arrival(self, watcher: ArrivalWatcher, sensors: list[str], anyone_home: bool | None) -> bool:
        if not sensors:
            return False
        readings: dict[str, tuple[float | None, str | None]] = {}
        for eid in sensors:
            state = self._state(eid)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            km = ArrivalWatcher.to_km(state.state, state.attributes.get("unit_of_measurement"))
            direction = self._state(ArrivalWatcher.direction_entity(eid))
            readings[eid] = (km, direction.state if direction is not None else None)
        return watcher.update(
            readings,
            float(self.config.get(CONF_ARRIVAL_KM, DEFAULT_ARRIVAL_KM)),
            anyone_home,
            dt_util.utcnow(),
        )

    # ----------------------------------------------------------- notifications
    def format_temp(self, celsius: float) -> str:
        """A temperature for a message, in the unit set in Home Assistant."""
        unit = ha_unit(self.hass)
        return f"{round(from_celsius(celsius, unit), 1):g} {unit_symbol(unit)}"

    async def notify(self, title: str, message: str, extra: list[str] | None = None) -> None:
        targets = list(dict.fromkeys(self.config.get(CONF_NOTIFY, []) + (extra or [])))
        for target in targets:
            domain, _, service = target.partition(".")
            if not service:
                domain, service = "notify", target
            await self._call(domain, service, {"title": title, "message": message})

    def _humidity_of(self, zone_id: str) -> float | None:
        if zone_id == HOUSE_ZONE_ID:
            return _float(self._state(self.config.get(CONF_HOUSE_HUMIDITY)))
        zone = self._zone(zone_id)
        return _float(self._state(zone.get(CONF_ZONE_HUMIDITY))) if zone else None

    @callback
    def _check_ventilation(self, states: dict[str, engine.ZoneState]) -> None:
        """Suggest airing when the outside air would dry the humid rooms."""
        c = self.config
        if not c.get(CONF_VENTILATE, True) or not c.get(CONF_OUTDOOR_HUMIDITY):
            self.air_rooms = []
            return
        rooms = {
            self.zone_name(zid): (st.room_temp, self._humidity_of(zid))
            for zid, st in states.items()
            if not (st.window_open or st.window_detected)
        }
        for eid, name, temp_eid in self.watched_rooms():
            rooms.setdefault(name, (self._temp(self._state(temp_eid)), _float(self._state(eid))))
        names, outside, inside = rooms_to_air(
            rooms,
            self._outdoor(),
            _float(self._state(c[CONF_OUTDOOR_HUMIDITY])),
            VENT_MIN_RH,
            VENT_MIN_DIFF,
        )
        self.air_rooms = names
        if not names or self.anyone_home is False:
            return
        now = dt_util.utcnow()
        if not VENT_HOURS[0] <= dt_util.now().hour < VENT_HOURS[1]:
            return
        if self._vent_last and now - self._vent_last < timedelta(hours=VENT_COOLDOWN_HOURS):
            return
        self._vent_last = now
        self._save()
        self.hass.async_create_task(
            self.notify(
                notify_text("vent_title", self.language),
                notify_text("vent", self.language, out=outside, inside=inside, zones=", ".join(names)),
                c.get(CONF_NOTIFY_WINDOW_TARGETS, []),
            )
        )

    @callback
    def _check_windows(self, states: dict[str, engine.ZoneState]) -> None:
        for zone_id, st in states.items():
            now_open = st.window_open or st.window_detected
            before = self._windows_seen.get(zone_id)
            self._windows_seen[zone_id] = now_open
            if before is False and now_open and self.config.get(CONF_NOTIFY_WINDOW, True):
                key = "window" if st.window_open else "window_drop"
                if self.control_enabled:
                    key += "_lowered"
                self.hass.async_create_task(
                    self.notify(
                        notify_text("window_title", self.language),
                        notify_text(key, self.language, zone=self.zone_name(zone_id)),
                        self.config.get(CONF_NOTIFY_WINDOW_TARGETS, []),
                    )
                )

    def _devices(self) -> list[str]:
        ids = [self.config[CONF_BOILER]] if self.config.get(CONF_BOILER) else []
        for zone in self.zones:
            ids += zone.get(CONF_ZONE_TRVS, []) + zone.get(CONF_ZONE_ACS, [])
        return ids

    async def _check_offline(self) -> None:
        if not self.config.get(CONF_NOTIFY_OFFLINE, True) or not self.config.get(CONF_NOTIFY):
            return
        now = dt_util.utcnow()
        lang = self.language
        for eid in self._devices():
            state = self._state(eid)
            name = state.name if state is not None else eid
            down = state is None or state.state == STATE_UNAVAILABLE
            if down and eid not in self._offline_notified:
                since = state.last_changed if state is not None else None
                if since is not None and now - since >= timedelta(minutes=OFFLINE_MINUTES):
                    self._offline_notified.add(eid)
                    await self.notify(
                        notify_text("offline_title", lang),
                        notify_text("offline", lang, device=name, minutes=OFFLINE_MINUTES),
                    )
            elif not down and eid in self._offline_notified:
                self._offline_notified.discard(eid)
                await self.notify(notify_text("offline_title", lang), notify_text("online", lang, device=name))

    def _demand_zone_names(self) -> list[str]:
        """Rooms whose valves asked for heat in the current plan."""
        if not self.plan:
            return []
        return [self.zone_name(zid) for zid, zp in self.plan.zones.items() if getattr(zp, "demand", False)]

    def runs_view(self, limit: int = 200) -> list[dict[str, Any]]:
        """The newest runs first, ready for the panel."""
        names = {z[CONF_ZONE_ID]: z.get(CONF_ZONE_NAME, z[CONF_ZONE_ID]) for z in self.zones}
        reasons = engine.REASONS.get(self.language, engine.REASONS["en"])
        out = []
        for run in reversed(self.runs[-limit:]):
            device = run["device"]
            is_ac = device.startswith(AC_PREFIX)
            out.append(
                {
                    **run,
                    "kind": run_kind(run),
                    "is_ac": is_ac,
                    "device_name": names.get(device[len(AC_PREFIX):], device[len(AC_PREFIX):]) if is_ac else None,
                    "unit": "kWh" if is_ac else "m³",
                    "reason_text": reasons.get(run.get("reason") or "", run.get("reason")),
                }
            )
        return out

    def efficiency(self, values: dict[str, float] | None = None) -> float | None:
        """Burner hours for heating per heating degree-day (lower is better)."""
        if values is None:
            values = {m: self.period_value(m, "week") for m in ("burner_h", "dhw_h", "hdd")}
        hdd = values.get("hdd", 0.0)
        if hdd < 1:
            return None
        hours = values.get("burner_h", 0.0)
        if self.split_hot_water:
            hours -= values.get("dhw_h", 0.0)
        return round(max(hours, 0.0) / hdd, 3)

    @callback
    def _add_degree_days(self) -> None:
        """Count how cold it was, so weeks with different weather can be compared."""
        now = dt_util.utcnow()
        outdoor = self._outdoor()
        if self._hdd_at is not None and outdoor is not None:
            seconds = min((now - self._hdd_at).total_seconds(), 600)
            if seconds > 0:
                self._add_period("hdd", max(0.0, HDD_BASE - outdoor) * seconds / 86400)
        self._hdd_at = now

    async def _check_meter_reminder(self) -> None:
        days = int(self.config.get(CONF_METER_REMINDER, DEFAULT_METER_REMINDER))
        if days <= 0 or not self.has_power or not self.config.get(CONF_NOTIFY):
            return
        now = dt_util.utcnow()
        last = None
        if self.last_manual_reading:
            last = dt_util.parse_datetime(self.last_manual_reading[1])
        if last is not None and now - last < timedelta(days=days):
            return
        if self._meter_reminded is not None and now - self._meter_reminded < timedelta(days=days):
            return
        self._meter_reminded = now
        self._save()
        await self.notify(
            notify_text("meter_title", self.language),
            notify_text("meter", self.language, days=days),
        )

    async def _on_report_time(self, now: datetime) -> None:
        await self._check_meter_reminder()
        if dt_util.as_local(now).day == 1:
            await self.async_send_monthly_report()
        if dt_util.as_local(now).weekday() != REPORT_WEEKDAY:
            return
        await self.async_send_weekly_report()

    async def async_send_weekly_report(self, force: bool = False) -> None:
        if not self.config.get(CONF_NOTIFY):
            return
        if not force and not self.config.get(CONF_WEEKLY_REPORT, True):
            return
        self._roll_periods()
        week = {m: self.period_value(m, "week") for m in self._empty_period()}
        text = weekly_report(
            week,
            self.last_week,
            self.language,
            self.hass.config.currency,
            self.has_power,
            self.has_ac_power,
            self.split_hot_water,
            has_heaters=self.has_heater_power,
            efficiency=self.efficiency(week),
            last_efficiency=self.efficiency(self.last_week) if self.last_week else None,
        )
        await self.notify(notify_text("report_title", self.language), text)

    async def async_send_monthly_report(self, force: bool = False) -> None:
        """Report on the month that ended: gas against AC, cost, savings (once per month)."""
        if not self.config.get(CONF_NOTIFY):
            return
        if not force and not self.config.get(CONF_MONTHLY_REPORT, True):
            return
        self._roll_periods()
        if self.last_month is None:
            return
        if not force and self._month_reported == self.last_month_key:
            return
        lang = self.language
        text = monthly_report(
            self.last_month,
            self.prev_month,
            lang,
            self.hass.config.currency,
            self.has_power,
            self.has_ac_power,
            self.split_hot_water,
            self.last_month_key,
            self.prev_month_key,
            has_heaters=self.has_heater_power,
        )
        self._month_reported = self.last_month_key
        self._save()
        await self.notify(notify_text("month_title", lang, month=month_name(self.last_month_key, lang)), text)

    # -------------------------------------------------------------- evaluation
    def _window_temp(
        self, key: str, start_key: str, end_key: str, start_def: str, end_def: str, at: datetime | None = None
    ) -> float | None:
        """A temperature set for a daily time window, while it is on (it may cross midnight).

        `at`: another moment than now.
        """
        temp = self.config.get(key)
        if temp is None:
            return None
        start = dt_util.parse_time(str(self.config.get(start_key, start_def)))
        end = dt_util.parse_time(str(self.config.get(end_key, end_def)))
        if start is None or end is None or start == end:
            return None
        now = (dt_util.as_local(at) if at is not None else dt_util.now()).time()
        inside = start <= now < end if start < end else (now >= start or now < end)
        return float(temp) if inside else None

    def _sensors_missing(self) -> list[str]:
        """Configured inputs that have not reported yet (Home Assistant just started)."""
        missing = []
        for key in (CONF_OUTDOOR, CONF_HOUSE_SENSOR, CONF_BOILER):
            eid = self.config.get(key)
            state = self._state(eid) if eid else None
            if eid and (state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN)):
                missing.append(eid)
        return missing

    async def async_evaluate(self) -> None:
        if self._eval_lock.locked():
            # one evaluation at a time: a slow device or forecast call must not let a
            # second one send the same commands (and count them as failed deliveries)
            self.async_schedule_evaluate()
            return
        async with self._eval_lock:
            await self._async_evaluate()

    async def _async_evaluate(self) -> None:
        if dt_util.utcnow() - self._setup_at < timedelta(seconds=STARTUP_GRACE_SECONDS):
            missing = self._sensors_missing()
            if missing:
                # deciding without them would pick the wrong source for a minute
                _LOGGER.debug("HeatWise %s: waiting for %s", self.name, ", ".join(missing))
                self.async_schedule_evaluate(delay=10)
                return
        self._roll_burner_day()
        self._add_degree_days()
        c = self.config
        self.anyone_home = self._presence()
        arriving = self._arriving()
        await self._refresh_forecast()
        ahead_mean, ahead_min = self._outdoor_ahead()
        house_temps = self._house_temps()
        house_cfg = engine.ZoneConfig(
            HOUSE_ZONE_ID, self.name, self._house_temps(), is_house=True
        )
        states = {
            HOUSE_ZONE_ID: self._zone_state(
                HOUSE_ZONE_ID,
                self.house_schedule(),
                c.get(CONF_WINDOWS, []),
                comfort=house_temps.comfort,
                humidity=c.get(CONF_HOUSE_HUMIDITY),
            )
        }
        zone_cfgs: list[engine.ZoneConfig] = []
        for zone in self.zones:
            zid = zone[CONF_ZONE_ID]
            zone_cfgs.append(
                engine.ZoneConfig(
                    zid,
                    zone[CONF_ZONE_NAME],
                    self._zone_temps(zone),
                    has_ac=bool(zone.get(CONF_ZONE_ACS)),
                    has_trv=bool(zone.get(CONF_ZONE_TRVS)),
                    trv_follow_boiler=bool(zone.get(CONF_ZONE_FOLLOW_BOILER, False)),
                )
            )
            st = self._zone_state(
                zid,
                self.zone_schedule(zone),
                zone.get(CONF_WINDOWS, []),
                preheat_schedule=self.zone_schedule(zone) or self.house_schedule(),
                comfort=self._zone_temps(zone).comfort,
                humidity=zone.get(CONF_ZONE_HUMIDITY),
            )
            st.ac_ours_running, st.ac_user_controlled = self._ac_flags(zone)
            st.comfort_ending = self._comfort_ending(self.zone_schedule(zone) or self.house_schedule())
            st.ac_done = self._ac_done_now(zid)
            previous = self.plan.zones.get(zid) if self.plan else None
            st.prev_demand = bool(previous and previous.demand)
            st.presence = self._zone_presence(zone)
            states[zid] = st

        house = engine.HouseState(
            anyone_home=self.anyone_home,
            outdoor_temp=self._outdoor(),
            warm_off_threshold=(
                float(c[CONF_WARM_OFF]) if c.get(CONF_WARM_OFF) is not None else None
            ),
            previous_source=self.previous_source,
            previous_warm_off=self.previous_warm_off,
            arriving=arriving,
            nearby=self._nearby(),
            night_temp=self._window_temp(CONF_NIGHT_TEMP, CONF_NIGHT_START, CONF_NIGHT_END,
                                         DEFAULT_NIGHT_START, DEFAULT_NIGHT_END),
            morning_temp=self._window_temp(CONF_MORNING_TEMP, CONF_MORNING_START, CONF_MORNING_END,
                                           DEFAULT_MORNING_START, DEFAULT_MORNING_END),
            outdoor_ahead_mean=ahead_mean,
            outdoor_ahead_min=ahead_min,
            long_away_temp=self._long_away_temp(),
        )
        self._update_device_care()
        for zid in states:
            self._learn_heat(zid)
            self._learn_cool(zid, states[zid])
        self._check_windows(states)
        self._check_watched()
        self._check_ventilation(states)
        plan = engine.evaluate(house_cfg, zone_cfgs, states, house, self._hybrid())
        self._note_ac_done(plan, states)
        self.zone_states = states
        if plan.source != self.previous_source or plan.warm_off != self.previous_warm_off:
            _LOGGER.info(
                "HeatWise %s: source %s (%s), warm_off=%s",
                self.name, plan.source, plan.source_reason, plan.warm_off,
            )
            self.previous_source = plan.source
            self.previous_warm_off = plan.warm_off
            self._save()
        self.plan = plan
        if self.control_enabled:
            await self._apply(plan)
        async_dispatcher_send(self.hass, SIGNAL_UPDATE.format(self.entry.entry_id))

    # ------------------------------------------------------------------ output
    async def _apply(self, plan: engine.Plan) -> None:
        c = self.config
        if self._needs_restore():
            await self._restore_after_fallback()
        if c.get(CONF_BOILER):
            await self._set_temperature(c[CONF_BOILER], plan.boiler_target, turn_on=False)
        for zone in self.zones:
            zp = plan.zones.get(zone[CONF_ZONE_ID])
            if zp is None:
                continue
            if zp.trv_target is not None:
                for trv in zone.get(CONF_ZONE_TRVS, []):
                    await self._set_temperature(trv, self._trv_setpoint(zone, trv, zp.trv_target), turn_on=True)
            for ac in zone.get(CONF_ZONE_ACS, []):
                await self._apply_ac(ac, zp)

    def _trv_setpoint(self, zone: dict[str, Any], trv: str, target: float) -> float:
        """The setpoint a valve gets: opened fully for the weekly exercise, else
        moved by how much warmer the valve reads than the room sensor."""
        if self.exercise_until is not None and self._exercises(zone):
            return 35.0  # clamped to the valve's maximum
        if target <= self._zone_temps(zone).frost:
            return target  # closed stays closed
        offset = self.trv_offsets.get(trv)
        if offset is None or not self._calibrates(zone):
            return target
        return target + offset

    def _exercises(self, zone: dict[str, Any]) -> bool:
        """Real valves are opened once a week; an electric heater would only run at full power."""
        return zone.get(CONF_ZONE_TRV_EXERCISE, True) and not self.is_electric(zone)

    def _calibrates(self, zone: dict[str, Any]) -> bool:
        return bool(zone.get(CONF_ZONE_SENSOR)) and zone.get(CONF_ZONE_TRV_CALIBRATE, True)

    @callback
    def _update_device_care(self) -> None:
        """Valve offsets against the room sensor, and the weekly valve exercise."""
        for zone in self.zones:
            trvs = zone.get(CONF_ZONE_TRVS, [])
            if not trvs or not self._calibrates(zone):
                for trv in trvs:
                    self.trv_offsets.pop(trv, None)
                continue
            room = self._temp(self._state(zone.get(CONF_ZONE_SENSOR)))
            for trv in trvs:
                reading = self._temp(self._state(trv), "current_temperature")
                offset = trv_offset(self.trv_offsets.get(trv), reading, room)
                if offset is not None:
                    self.trv_offsets[trv] = offset
        now = dt_util.utcnow()
        if self.exercise_until is not None and now >= self.exercise_until:
            self.exercise_until = None
            _LOGGER.info("HeatWise valve exercise done")
        local = dt_util.now()
        if self.exercise_until is None and exercise_due(local, self._exercise_done):
            if any(z.get(CONF_ZONE_TRVS) and self._exercises(z) for z in self.zones):
                self.exercise_until = now + timedelta(minutes=EXERCISE_MINUTES)
                _LOGGER.info("HeatWise valve exercise: opening the radiator valves for %s minutes", EXERCISE_MINUTES)
            self._exercise_done = local.date().isoformat()
            self._save()

    def battery_entities(self) -> dict[str, str]:
        """Battery entities of the devices HeatWise uses, with the device name."""
        c = self.config
        ids = list(self._devices())
        ids += [c[k] for k in (CONF_HOUSE_SENSOR, CONF_HOUSE_HUMIDITY) if c.get(k)]
        ids += c.get(CONF_WINDOWS, [])
        for zone in self.zones:
            ids += [zone[k] for k in (CONF_ZONE_SENSOR, CONF_ZONE_HUMIDITY) if zone.get(k)]
            ids += zone.get(CONF_WINDOWS, [])
        ent_reg = er.async_get(self.hass)
        dev_reg = dr.async_get(self.hass)
        found: dict[str, str] = {}
        for device_id in {e.device_id for eid in ids if (e := ent_reg.async_get(eid)) and e.device_id}:
            device = dev_reg.async_get(device_id)
            name = (device.name_by_user or device.name) if device else None
            for entry in er.async_entries_for_device(ent_reg, device_id):
                if entry.domain not in ("sensor", "binary_sensor") or entry.disabled_by:
                    continue
                if (entry.device_class or entry.original_device_class) == "battery":
                    found[entry.entity_id] = name or entry.entity_id
        return found

    async def _check_batteries(self) -> None:
        if not self.config.get(CONF_NOTIFY_BATTERY, True):
            return
        changed = False
        for eid, device in self.battery_entities().items():
            state = self._state(eid)
            was = self.battery_low.get(eid, False)
            low = battery_low(state.state if state is not None else None, was)
            if low is None or low == was:
                continue
            self.battery_low[eid] = low
            changed = True
            if low and self.config.get(CONF_NOTIFY):
                level = f"{float(state.state):.0f} %" if eid.startswith("sensor.") else "!"
                await self.notify(
                    notify_text("battery_title", self.language),
                    notify_text("battery", self.language, device=device, level=level),
                )
        if changed:
            self._save()

    async def _apply_ac(self, entity_id: str, zp: engine.ZonePlan) -> None:
        state = self._state(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return
        if zp.ac_action == engine.AC_HEAT and zp.ac_setpoint is not None:
            if state.state != "off" and entity_id not in self.ac_owned:
                return  # a person is using it
            if entity_id in self.ac_blocked:
                return
            self.ac_owned.add(entity_id)
            await self._set_temperature(entity_id, zp.ac_setpoint, turn_on=True, hvac="heat")
            self._save()
        elif zp.ac_action == engine.AC_OFF and entity_id in self.ac_owned:
            if state.state != "off":
                self._last_sent[entity_id] = (0.0, dt_util.utcnow())
                await self._call("climate", "turn_off", {ATTR_ENTITY_ID: entity_id})
            self.ac_owned.discard(entity_id)
            self._save()

    async def _set_temperature(
        self, entity_id: str, temperature: float, turn_on: bool, hvac: str = "heat"
    ) -> None:
        state = self._state(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return
        attrs = state.attributes
        # thermostats take and show temperatures in the unit set in Home Assistant
        unit = ha_unit(self.hass)
        temperature = from_celsius(temperature, unit)
        step = float(attrs.get("target_temp_step") or (0.5 if unit == "°C" else 1.0))
        low = float(attrs.get("min_temp", from_celsius(5, unit)))
        high = float(attrs.get("max_temp", from_celsius(35, unit)))
        value = round(round(temperature / step) * step, 2)
        value = min(max(value, low), high)

        if state.state == "off":
            if not turn_on:
                return
            if hvac in attrs.get("hvac_modes", []):
                self._last_sent[entity_id] = (value, dt_util.utcnow())
                await self._call("climate", "set_hvac_mode", {ATTR_ENTITY_ID: entity_id, "hvac_mode": hvac})
        elif hvac == "heat" and turn_on and state.state not in ("heat", "heat_cool") and "heat" in attrs.get("hvac_modes", []):
            self._last_sent[entity_id] = (value, dt_util.utcnow())
            await self._call("climate", "set_hvac_mode", {ATTR_ENTITY_ID: entity_id, "hvac_mode": "heat"})

        presets = attrs.get("preset_modes") or []
        if attrs.get("preset_mode") in SCHEDULE_PRESETS and "manual" in presets:
            self._last_sent[entity_id] = (value, dt_util.utcnow())
            await self._call("climate", "set_preset_mode", {ATTR_ENTITY_ID: entity_id, "preset_mode": "manual"})

        current = _float(state, ATTR_TEMPERATURE)
        now = dt_util.utcnow()
        pending = track_delivery(self._deliveries.get(entity_id), value, current, step, now)
        if pending is None:
            self._deliveries.pop(entity_id, None)
            return
        self._deliveries[entity_id] = pending
        if delivery_failed(pending, DELIVERY_ATTEMPTS, DELIVERY_MINUTES, now):
            pending.notified = True
            _LOGGER.warning("HeatWise: %s does not take %s after %s attempts", entity_id, value, pending.attempts)
            if self.config.get(CONF_NOTIFY_OFFLINE, True) and self.config.get(CONF_NOTIFY):
                self.hass.async_create_task(
                    self.notify(
                        notify_text("command_title", self.language),
                        notify_text(
                            "command", self.language, device=state.name,
                            temp=f"{value:g} {unit_symbol(unit)}", attempts=pending.attempts,
                        ),
                    )
                )
        self._last_sent[entity_id] = (value, now)
        await self._call(
            "climate", "set_temperature", {ATTR_ENTITY_ID: entity_id, ATTR_TEMPERATURE: value}
        )

    async def _call(self, domain: str, service: str, data: dict[str, Any]) -> None:
        try:
            await self.hass.services.async_call(domain, service, data, blocking=True)
        except Exception as err:  # noqa: BLE001 - one bad device must not stop the house
            _LOGGER.warning("HeatWise could not call %s.%s %s: %s", domain, service, data, err)

    # -------------------------------------------------------------- reporting
    def explanation(self, zone_id: str = HOUSE_ZONE_ID) -> str | None:
        if self.plan is None:
            return None
        lang = self.language
        if zone_id == HOUSE_ZONE_ID:
            text = engine.explain(self.plan.house_reason, lang)
            if self.has_ac:
                text += " · " + engine.explain(self.plan.source_reason, lang)
            if not self.control_enabled:
                text += " · " + engine.explain("observing", lang)
            return text
        zp = self.plan.zones.get(zone_id)
        return engine.explain(zp.reason, lang) if zp else None

    def diagnostics(self) -> dict[str, Any]:
        plan = self.plan
        return {
            "control_enabled": self.control_enabled,
            "use_ac": self.use_ac,
            "anyone_home": self.anyone_home,
            "presets": self.presets,
            "overrides": self.overrides,
            "ac_owned": sorted(self.ac_owned),
            "ac_blocked": self.ac_blocked,
            "burner_runtime_seconds": self.burner_runtime_seconds,
            "language": self.language,
            "heat_rates": self.heat_rates,
            "heat_samples": self.heat_samples,
            "cool_rates": self.cool_rates,
            "heat_rate_now": {
                zid: self.heat_rate(zid, self._outdoor())
                for zid in self.zone_ids()
            },
            "forecast": {
                "entity": self._weather_entity(),
                "hours": len(self.forecast),
                "ahead": self._outdoor_ahead(),
                "fetched": self._forecast_at.isoformat() if self._forecast_at else None,
            },
            "empty_since": self._empty_since.isoformat() if self._empty_since else None,
            "heat_sessions": {k: v.as_dict() for k, v in self._heat_sessions.items()},
            "room_models": {k: m.as_dict() for k, m in self.models.items()},
            "warmup_minutes_now": {
                zid: self.warmup_estimate(zid, 1.0) for zid in self.zone_ids()
            },
            "preheating": self.preheating,
            "trv_offsets": self.trv_offsets,
            "deliveries": {eid: vars(d) | {"first": d.first.isoformat()} for eid, d in self._deliveries.items()},
            "exercise": {"until": self.exercise_until.isoformat() if self.exercise_until else None, "done": self._exercise_done},
            "electric_rooms": [z[CONF_ZONE_ID] for z in self.zones if self.is_electric(z)],
            "battery_low": self.battery_low,
            "coasting": self.coasting,
            "cool_sessions": {
                k: [v[0].isoformat(), v[1], round(v[2] / v[3], 1) if v[3] else None]
                for k, v in self._cool_sessions.items()
            },
            "air_rooms": self.air_rooms,
            "humidity": {k: dict(v) for k, v in self.humidity_view.items()},
            "watched_rooms": [list(r) for r in self.watched_rooms()],
            "arrival": {
                "until": self.arrival.until.isoformat() if self.arrival.until else None,
                "who": self.arrival.who,
                "farthest_km": self.arrival.farthest,
            },
            "zone_people": {
                zid: {
                    "home": home,
                    "empty_since": self._zone_empty_since[zid].isoformat() if zid in self._zone_empty_since else None,
                    "arriving_until": (
                        self.zone_arrival[zid].until.isoformat()
                        if zid in self.zone_arrival and self.zone_arrival[zid].until else None
                    ),
                }
                for zid, home in self.zone_home.items()
            },
            "last_week": self.last_week,
            "equipment": vars(self.equipment),
            "gas": {
                "rate": self.gas_rate,
                "rate_learned": self.gas_rate_learned,
                "calibrations": self.gas_calibrations,
                "baseline": self.gas_baseline,
                "today_m3": self.gas_today_live,
                "total_m3": self.gas_total_live,
                "by_power": self.gas_by_power,
                "burner_power": self.burner_power,
                "power_ref": self.power_ref,
                "load_hours_total": round(self.burner_load_live_seconds / 3600, 3),
                "last_manual_reading": self.last_manual_reading,
            },
            "hot_water": {
                "split": self.split_hot_water,
                "heat_demand": self.heat_demand,
                "demand_off_at": self._demand_off_at.isoformat() if self._demand_off_at else None,
            },
            "windows_detected": self.windows_detected,
            "plan": None
            if plan is None
            else {
                "source": plan.source,
                "source_reason": plan.source_reason,
                "warm_off": plan.warm_off,
                "boiler_target": plan.boiler_target,
                "house_reason": plan.house_reason,
                "cop": plan.cop,
                "cost_gas": plan.cost_gas,
                "cost_ac": plan.cost_ac,
                "zones": {k: vars(v) for k, v in plan.zones.items()},
            },
        }
