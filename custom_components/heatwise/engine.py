"""HeatWise decision engine.

Pure Python, no Home Assistant imports, so every rule can be unit tested.
The controller collects a snapshot of the house, calls :func:`evaluate`
and applies the resulting :class:`Plan` to the real devices.
"""

from __future__ import annotations

from dataclasses import dataclass, field

SOURCE_BOILER = "boiler"
SOURCE_AC = "ac"

HYBRID_AUTO = "auto"
HYBRID_BOILER = "boiler_only"
HYBRID_AC = "ac_only"

PRESET_SCHEDULE = "schedule"
PRESET_COMFORT = "comfort"
PRESET_ECO = "eco"
PRESET_AWAY = "away"
PRESET_BOOST = "boost"
PRESETS = [PRESET_SCHEDULE, PRESET_COMFORT, PRESET_ECO, PRESET_AWAY, PRESET_BOOST]

AC_HEAT = "heat"
AC_OFF = "off"
AC_NONE = "none"

BOOST_DELTA = 2.0
DEMAND_MARGIN = 0.3
# How far above its own reading the main thermostat is pushed so it really fires
# when a valve room far from it needs heat; never more than this above that room.
_SETBACK = {"schedule_eco", "coast", "nearby", "night", "preset_eco", "preset_away", "away", "long_away", "off", "warm_outside", "window_open", "window_drop",
            "people_away", "people_nearby", "people_long_away"}
DEMAND_BOOST = 0.5
# A radiator valve opens only well below its setpoint (its own hysteresis): while the
# room needs heat its setpoint is raised this much, so the valve really opens.
TRV_BOOST = 1.0
DEMAND_BOOST_MAX = 1.5


@dataclass
class Temps:
    """Temperature levels of a zone, in the house unit."""

    comfort: float = 21.0
    eco: float = 18.0
    away: float = 16.0
    frost: float = 7.0


@dataclass
class ZoneConfig:
    """Static description of a zone (the house itself is zone ``house``)."""

    zone_id: str
    name: str
    temps: Temps = field(default_factory=Temps)
    has_ac: bool = False
    has_trv: bool = False
    is_house: bool = False
    trv_follow_boiler: bool = False


@dataclass
class Presence:
    """Presence of the people linked to one room (they alone decide its away levels)."""

    anyone_home: bool | None = None
    arriving: bool = False
    nearby: bool = False
    long_away_temp: float | None = None


@dataclass
class ZoneState:
    """Live state of a zone."""

    room_temp: float | None = None
    schedule_on: bool | None = None
    window_open: bool = False
    window_detected: bool = False
    preset: str = PRESET_SCHEDULE
    override_temp: float | None = None
    enabled: bool = True
    ac_ours_running: bool = False
    ac_user_controlled: bool = False
    preheat: bool = False
    coast: bool = False  # comfort ends soon and the room stays warm without heating
    min_temp: float | None = None  # floor against mould while humidity stays high
    prev_demand: bool = False  # the room was asking for heat at the last evaluation
    comfort_ending: bool = False  # the schedule leaves comfort within a few minutes
    ac_done: bool = False  # the AC already brought the room to target in this schedule period
    # the room's own people (None: the room follows the whole house)
    presence: Presence | None = None


@dataclass
class HybridConfig:
    """How HeatWise chooses between the boiler and the air conditioners."""

    mode: str = HYBRID_AUTO
    ac_threshold: float = 8.0
    gas_price: float | None = None
    electricity_price: float | None = None
    boiler_efficiency: float = 0.92
    cop_at_7: float = 3.5
    cop_slope: float = 0.08
    min_cop: float = 1.5
    ac_min_outdoor: float = -15.0
    ac_offset: float = 2.0
    ac_hyst_on: float = 0.5
    ac_hyst_off: float = 0.3
    # what the rest of the house is kept at while the air conditioners heat
    # (None: the away level)
    boiler_while_ac: float | None = None
    # the highest the main thermostat may be pushed so a valve room gets heat
    # (None: no limit); the rest of the house warms up too when it is
    valve_ceiling: float | None = None


@dataclass
class HouseState:
    """Live state shared by every zone."""

    anyone_home: bool | None = None
    outdoor_temp: float | None = None
    warm_off_threshold: float | None = None
    previous_source: str = SOURCE_BOILER
    previous_warm_off: bool = False
    arriving: bool = False
    nearby: bool = False  # nobody home, but someone is close by (e.g. in town)
    night_temp: float | None = None  # set during the night window: eco is lowered to it
    morning_temp: float | None = None  # set during the morning window: comfort is capped at it
    # weather forecast for the next hours (None without a forecast)
    outdoor_ahead_mean: float | None = None
    outdoor_ahead_min: float | None = None
    long_away_temp: float | None = None  # set once nobody has been home for long


@dataclass
class ZonePlan:
    """What should happen in one zone."""

    zone_id: str
    target: float
    reason: str
    demand: bool = False
    trv_target: float | None = None
    ac_action: str = AC_NONE
    ac_setpoint: float | None = None


@dataclass
class Plan:
    """The full decision for the house."""

    source: str
    source_reason: str
    warm_off: bool
    boiler_target: float
    house_reason: str
    zones: dict[str, ZonePlan]
    cop: float | None = None
    cost_gas: float | None = None
    cost_ac: float | None = None


def cop_at(outdoor: float, hybrid: HybridConfig) -> float:
    """Rough heat pump COP at an outdoor temperature (linear model)."""
    return max(hybrid.min_cop, hybrid.cop_at_7 + hybrid.cop_slope * (outdoor - 7.0))


def decide_warm_off(house: HouseState) -> bool:
    """True when it is warm enough outside to stop heating (1 °C hysteresis)."""
    thr = house.warm_off_threshold
    if thr is None or house.outdoor_temp is None:
        return False
    # with a forecast, stop already when every coming hour will be warm enough
    ahead = house.outdoor_ahead_min
    if house.previous_warm_off:
        return house.outdoor_temp > thr - 1.0 or (ahead is not None and ahead > thr - 1.0)
    return house.outdoor_temp > thr or (ahead is not None and ahead > thr)


def warm_soon(house: HouseState) -> bool:
    """Heating stopped because of the forecast, while it is not yet warm outside."""
    thr = house.warm_off_threshold
    return thr is not None and house.outdoor_temp is not None and house.outdoor_temp <= thr


def decide_source(
    house: HouseState, hybrid: HybridConfig, any_ac: bool
) -> tuple[str, str, float | None, float | None, float | None]:
    """Pick the heat source. Returns (source, reason, cop, cost_gas, cost_ac)."""
    if not any_ac:
        return SOURCE_BOILER, "no_ac", None, None, None
    if hybrid.mode == HYBRID_BOILER:
        return SOURCE_BOILER, "forced_boiler", None, None, None
    if hybrid.mode == HYBRID_AC:
        return SOURCE_AC, "forced_ac", None, None, None
    out = house.outdoor_temp
    if out is None:
        return SOURCE_BOILER, "no_outdoor", None, None, None
    if out < hybrid.ac_min_outdoor:
        return SOURCE_BOILER, "too_cold_for_ac", None, None, None
    if house.outdoor_ahead_mean is not None:
        # look at the next hours too, so a cold morning before a mild day (or the
        # other way round) does not pick the source that is only cheaper right now
        out = (out + house.outdoor_ahead_mean) / 2

    was_ac = house.previous_source == SOURCE_AC
    if hybrid.gas_price is not None and hybrid.electricity_price is not None:
        cop = cop_at(out, hybrid)
        cost_gas = hybrid.gas_price / max(hybrid.boiler_efficiency, 0.1)
        cost_ac = hybrid.electricity_price / cop
        limit = cost_gas * (1.05 if was_ac else 0.95)
        if cost_ac <= limit:
            return SOURCE_AC, "ac_cheaper", cop, cost_gas, cost_ac
        return SOURCE_BOILER, "gas_cheaper", cop, cost_gas, cost_ac

    thr = hybrid.ac_threshold + (-0.5 if was_ac else 0.5)
    if out > thr:
        return SOURCE_AC, "above_threshold", None, None, None
    return SOURCE_BOILER, "below_threshold", None, None, None


_NO_FLOOR = ("off", "warm_outside", "window_open", "window_drop", "manual")


def zone_target(
    cfg: ZoneConfig,
    state: ZoneState,
    house: HouseState,
    warm_off: bool,
    house_schedule_on: bool | None,
) -> tuple[float, str]:
    """Target temperature of a zone and the rule that decided it."""
    target, reason = _zone_target(cfg, state, house, warm_off, house_schedule_on)
    if reason == "schedule_eco" and house.night_temp is not None and house.night_temp < target:
        target, reason = house.night_temp, "night"
    elif reason == "schedule_comfort" and house.morning_temp is not None and house.morning_temp < target:
        target, reason = house.morning_temp, "morning"
    if state.min_temp is not None and target < state.min_temp and reason not in _NO_FLOOR:
        return state.min_temp, "mould"
    return target, reason


def _zone_target(
    cfg: ZoneConfig,
    state: ZoneState,
    house: HouseState,
    warm_off: bool,
    house_schedule_on: bool | None,
) -> tuple[float, str]:
    t = cfg.temps
    if not state.enabled:
        return t.frost, "off"
    if warm_off:
        return t.frost, "warm_outside"
    if state.window_open:
        return t.frost, "window_open"
    if state.window_detected:
        return t.frost, "window_drop"
    if state.override_temp is not None:
        return max(state.override_temp, t.frost), "manual"
    preset = state.preset
    if preset == PRESET_COMFORT:
        return t.comfort, "preset_comfort"
    if preset == PRESET_ECO:
        return t.eco, "preset_eco"
    if preset == PRESET_AWAY:
        return t.away, "preset_away"
    if preset == PRESET_BOOST:
        return t.comfort + BOOST_DELTA, "preset_boost"
    who: Presence | HouseState = state.presence or house
    own = "people_" if state.presence is not None else ""
    arriving = who.anyone_home is False and who.arriving
    if who.anyone_home is False and not arriving and who.nearby:
        return t.eco, own + "nearby"
    if who.anyone_home is False and not arriving:
        if who.long_away_temp is not None and who.long_away_temp < t.away:
            return max(who.long_away_temp, t.frost), own + "long_away"
        return t.away, own + "away"
    schedule_on = state.schedule_on if state.schedule_on is not None else house_schedule_on
    if schedule_on is None:
        target, reason = t.comfort, "home"
    elif schedule_on and state.coast:
        target, reason = t.eco, "coast"
    elif schedule_on:
        target, reason = t.comfort, "schedule_comfort"
    elif state.preheat:
        target, reason = t.comfort, "preheat"
    else:
        target, reason = t.eco, "schedule_eco"
    return target, (own + "arriving" if arriving else reason)


def _ac_action(
    cfg: ZoneConfig,
    state: ZoneState,
    target: float,
    source: str,
    hybrid: HybridConfig,
    reason: str = "",
) -> tuple[str, float | None]:
    if not cfg.has_ac or state.ac_user_controlled:
        return AC_NONE, None
    # an early start is done by the radiator valve alone: an AC is loud at dawn
    if source != SOURCE_AC or target <= cfg.temps.frost or reason == "preheat":
        return (AC_OFF if state.ac_ours_running else AC_NONE), None
    room = state.room_temp
    if room is None:
        # No room sensor: let the AC regulate on its own sensor.
        return AC_HEAT, target
    if state.ac_done:
        return (AC_OFF if state.ac_ours_running else AC_NONE), None
    start = room < target - hybrid.ac_hyst_on and not state.comfort_ending
    want = start or (state.ac_ours_running and room < target + hybrid.ac_hyst_off)
    if want:
        return AC_HEAT, target + hybrid.ac_offset
    return (AC_OFF if state.ac_ours_running else AC_NONE), None


def evaluate(
    house_cfg: ZoneConfig,
    zones: list[ZoneConfig],
    states: dict[str, ZoneState],
    house: HouseState,
    hybrid: HybridConfig,
) -> Plan:
    """Decide what every device should do right now."""
    house_state = states.get(house_cfg.zone_id, ZoneState())
    warm_off = decide_warm_off(house)
    any_ac = any(z.has_ac for z in zones)
    source, source_reason, cop, cost_gas, cost_ac = decide_source(house, hybrid, any_ac)
    if warm_off or not house_state.enabled:
        source = SOURCE_BOILER
        source_reason = ("warm_soon" if warm_soon(house) else "warm_outside") if warm_off else "off"

    house_target, house_reason = zone_target(
        house_cfg, house_state, house, warm_off, None
    )
    house_schedule = house_state.schedule_on

    # Base boiler target: the house target, or a lower level while the ACs heat.
    if source == SOURCE_AC:
        keep = hybrid.boiler_while_ac if hybrid.boiler_while_ac is not None else house_cfg.temps.away
        boiler_target = min(house_target, max(keep, house_cfg.temps.frost))
    else:
        boiler_target = house_target

    plans: dict[str, ZonePlan] = {}
    demand_targets: list[float] = []
    for cfg in zones:
        st = states.get(cfg.zone_id, ZoneState())
        target, reason = zone_target(cfg, st, house, warm_off, house_schedule)
        # Ask for heat below target - margin, and keep asking until the target is
        # reached, so valve and boiler do not flap around the margin.
        demand = st.room_temp is not None and (
            st.room_temp < target - DEMAND_MARGIN or (st.prev_demand and st.room_temp < target)
        )
        zone_on_ac = source == SOURCE_AC and cfg.has_ac
        ac_action, ac_setpoint = _ac_action(cfg, st, target, source, hybrid, reason)
        plan = ZonePlan(
            zone_id=cfg.zone_id,
            target=target,
            reason=reason,
            demand=demand,
            ac_action=ac_action,
            ac_setpoint=ac_setpoint,
        )
        if cfg.has_trv and not cfg.trv_follow_boiler:
            if zone_on_ac and reason != "preheat":
                plan.trv_target = min(target, cfg.temps.away)
            else:
                plan.trv_target = target + TRV_BOOST if demand else target
                if demand:
                    demand_targets.append(target)
        plans[cfg.zone_id] = plan

    if demand_targets and not warm_off and house_state.enabled:
        wanted = max(demand_targets)
        push = wanted
        # The wall thermostat sits in another, often warmer, room: ask a little
        # above what it reads so the boiler starts, within a safe ceiling.
        # Only while the house itself is set back is the boost left out: at night or
        # with nobody home a cool valve room must not warm the whole house up.
        if house_state.room_temp is not None and house_reason not in _SETBACK:
            boost = min(house_state.room_temp + DEMAND_BOOST, wanted + DEMAND_BOOST_MAX)
            push = max(push, round(boost * 2) / 2)
        if hybrid.valve_ceiling is not None:
            # the user would rather have the valve room a little cool than the whole house warm
            push = min(push, hybrid.valve_ceiling)
        if house_reason == "morning":
            push = min(push, max(house_target, wanted))  # a short morning: no warming above it
        boiler_target = max(boiler_target, push)

    for cfg in zones:
        if cfg.has_trv and cfg.trv_follow_boiler:
            plan = plans[cfg.zone_id]
            # an open window or a switched-off room keeps its valve closed
            plan.trv_target = plan.target if plan.target <= cfg.temps.frost else boiler_target

    return Plan(
        source=source,
        source_reason=source_reason,
        warm_off=warm_off,
        boiler_target=boiler_target,
        house_reason=house_reason,
        zones=plans,
        cop=cop,
        cost_gas=cost_gas,
        cost_ac=cost_ac,
    )


REASONS: dict[str, dict[str, str]] = {
    "en": {
        "off": "HeatWise is off: frost protection only",
        "warm_outside": "Warm outside: heating stopped",
        "window_open": "Window open: heating lowered",
        "window_drop": "Temperature dropped fast: window probably open",
        "mould": "Humidity is high: kept warm against mould",
        "manual": "Manual temperature",
        "preset_comfort": "Comfort preset",
        "preset_eco": "Eco preset",
        "preset_away": "Away preset",
        "preset_boost": "Boost",
        "away": "Nobody home",
        "long_away": "Nobody home for a long time: lowered further",
        "warm_soon": "It will be warm soon (forecast): heating stopped",
        "home": "Someone is home",
        "schedule_comfort": "Schedule: comfort",
        "schedule_eco": "Schedule: eco",
        "night": "Night",
        "morning": "Morning",
        "preheat": "Warming up before the schedule",
        "coast": "Stays warm until comfort ends: heating stopped early",
        "arriving": "Someone is on the way home",
        "nearby": "Nobody home, but someone is close by: eco",
        "people_away": "This room's people are away",
        "people_long_away": "This room's people are away for long: lowered further",
        "people_arriving": "This room's people are on the way home",
        "people_nearby": "This room's people are close by: eco",
        "no_ac": "No air conditioner configured",
        "forced_boiler": "Boiler only (set by you)",
        "forced_ac": "Air conditioner only (set by you)",
        "no_outdoor": "No outdoor temperature: boiler",
        "too_cold_for_ac": "Too cold for the air conditioner",
        "ac_cheaper": "Air conditioner is cheaper now",
        "gas_cheaper": "Gas is cheaper now",
        "above_threshold": "Mild outside: air conditioner",
        "below_threshold": "Cold outside: boiler",
    },
    "ro": {
        "off": "HeatWise e oprit: doar protecție la îngheț",
        "warm_outside": "Cald afară: încălzirea e oprită",
        "window_open": "Fereastră deschisă: încălzire redusă",
        "window_drop": "Temperatura a scăzut brusc: probabil fereastră deschisă",
        "mould": "Umiditate mare: ținută caldă contra mucegaiului",
        "manual": "Temperatură setată manual",
        "preset_comfort": "Mod confort",
        "preset_eco": "Mod eco",
        "preset_away": "Mod plecat",
        "preset_boost": "Boost",
        "away": "Nu e nimeni acasă",
        "long_away": "Nu e nimeni acasă de mult: temperatură mai joasă",
        "warm_soon": "Se încălzește afară curând (prognoză): încălzirea e oprită",
        "home": "E cineva acasă",
        "schedule_comfort": "Program: confort",
        "schedule_eco": "Program: eco",
        "night": "Noapte",
        "morning": "Dimineață",
        "preheat": "Încălzește din timp pentru program",
        "coast": "Rămâne cald până se termină confortul: încălzirea s-a oprit mai devreme",
        "arriving": "Cineva vine spre casă",
        "nearby": "Nu e nimeni acasă, dar cineva e aproape: eco",
        "people_away": "Cei din camera asta sunt plecați",
        "people_long_away": "Cei din camera asta sunt plecați de mult: temperatură mai joasă",
        "people_arriving": "Cei din camera asta vin spre casă",
        "people_nearby": "Cei din camera asta sunt aproape: eco",
        "no_ac": "Niciun aer condiționat configurat",
        "forced_boiler": "Doar centrala (setat de tine)",
        "forced_ac": "Doar aerul condiționat (setat de tine)",
        "no_outdoor": "Fără temperatură exterioară: centrala",
        "too_cold_for_ac": "Prea frig pentru aerul condiționat",
        "ac_cheaper": "Aerul condiționat e mai ieftin acum",
        "gas_cheaper": "Gazul e mai ieftin acum",
        "above_threshold": "Afară e blând: aer condiționat",
        "below_threshold": "Afară e frig: centrala",
    },
}


def explain(reason: str, language: str = "en") -> str:
    """Human readable text for a reason code."""
    table = REASONS.get(language[:2].lower(), REASONS["en"])
    return table.get(reason, REASONS["en"].get(reason, reason))
