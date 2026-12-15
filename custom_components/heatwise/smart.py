"""Smart start helpers: preheat before the schedule, arrival home, messages.

Kept free of Home Assistant state handling where possible so they are easy to test.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta
from typing import Any

from .const import (
    ARRIVAL_LATCH_MINUTES,
    ARRIVAL_MIN_PROGRESS_KM,
    COOL_COMFORT_SLACK,
    COOL_K_MAX,
    COOL_K_MIN,
    COOL_MIN_DIFF,
    COOL_MIN_DROP,
    COOL_MIN_HOURS,
    HEAT_RATE_MAX,
    HEAT_RATE_MIN,
    HEAT_SAMPLES_KEEP,
    HEAT_SAMPLES_MIN,
    HEAT_SAMPLES_SPREAD,
    HEAT_SLOPE_MAX,
    MOULD_COLD_RH_MARGIN,
    MOULD_HYSTERESIS,
    WINDOW_CLOSED_RISE,
    WINDOW_MIN_OPEN_MINUTES,
)

_UNIT_TO_KM = {"m": 0.001, "km": 1.0, "mi": 1.609344, "ft": 0.0003048, "yd": 0.0009144}


def preheat_due(
    next_on: datetime | None,
    now: datetime,
    gap: float | None,
    rate: float,
    max_minutes: float,
) -> bool:
    """True when the comfort period starts soon enough that heating must begin now.

    ``gap`` is how many degrees the room is below comfort, ``rate`` how many
    degrees per hour the house gains while heating.
    """
    if next_on is None or gap is None or gap <= 0:
        return False
    minutes_left = (next_on - now).total_seconds() / 60
    if minutes_left <= 0:
        return False
    rate = min(max(rate, HEAT_RATE_MIN), HEAT_RATE_MAX)
    lead = min(gap / rate * 60, max_minutes)
    return minutes_left <= lead


def cool_rate(
    previous: float | None, start: float, end: float, outdoor: float, hours: float
) -> float | None:
    """New cooling constant k (per hour) from one cool-down, smoothed with the previous one.

    With heating off a room loses heat in proportion to how much warmer it is than
    outside: room(t) = outdoor + (start - outdoor) * exp(-k t).
    """
    if hours < COOL_MIN_HOURS or start - end < COOL_MIN_DROP:
        return None
    if start - outdoor < COOL_MIN_DIFF or end - outdoor <= 0:
        return None
    k = math.log((start - outdoor) / (end - outdoor)) / hours
    if not COOL_K_MIN <= k <= COOL_K_MAX:
        return None
    if previous:
        k = 0.7 * previous + 0.3 * k
    return round(k, 4)


def predict_cooling(room: float, outdoor: float, k: float, hours: float) -> float:
    """Room temperature after ``hours`` with the heating off."""
    if room <= outdoor:
        return room
    return outdoor + (room - outdoor) * math.exp(-k * max(hours, 0.0))


def coast_due(
    comfort_end: datetime | None,
    now: datetime,
    room: float | None,
    comfort: float | None,
    outdoor: float | None,
    k: float | None,
    max_minutes: float,
    margin: float,
) -> bool:
    """True when the heating can stop now and the room still be warm enough at ``comfort_end``."""
    if None in (comfort_end, room, comfort, outdoor) or not k:
        return False
    minutes_left = (comfort_end - now).total_seconds() / 60
    if minutes_left <= 0 or minutes_left > max_minutes:
        return False
    if room < comfort - COOL_COMFORT_SLACK:
        return False
    return predict_cooling(room, outdoor, k, minutes_left / 60) >= comfort - margin


def absolute_humidity(temp: float, rh: float) -> float:
    """Grams of water per m³ of air at ``temp`` °C and ``rh`` % relative humidity."""
    saturation = 6.112 * math.exp(17.67 * temp / (temp + 243.5))  # hPa
    return saturation * rh * 2.1674 / (273.15 + temp)


_TARIFF_PART = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*=\s*(\d+(?:[.,]\d+)?)\s*$")


def parse_tariff(text: str | None) -> list[tuple[int, int, float]]:
    """Time-of-use price intervals as (start minute, end minute, price).

    Written as ``07:00-22:00=1.20; 22:00-07:00=0.75`` (also separated by new
    lines or commas between intervals). An interval may run past midnight,
    ``24:00`` is the end of the day. Raises ValueError on anything else.
    """
    parts = [p for p in re.split(r"[;\n]+", text or "") if p.strip()]
    out: list[tuple[int, int, float]] = []
    for part in parts:
        match = _TARIFF_PART.match(part)
        if not match:
            raise ValueError(part.strip())
        h1, m1, h2, m2 = (int(match.group(i)) for i in range(1, 5))
        start, end = h1 * 60 + m1, h2 * 60 + m2
        if h1 > 23 or m1 > 59 or m2 > 59 or end > 24 * 60 or start == end:
            raise ValueError(part.strip())
        out.append((start, end, float(match.group(5).replace(",", "."))))
    return out


def tariff_price(tariff: list[tuple[int, int, float]], minute: int) -> float | None:
    """The price at ``minute`` of the day (None in an hour the tariff leaves out)."""
    for start, end, price in tariff:
        if start < end and start <= minute < end:
            return price
        if start > end and (minute >= start or minute < end):
            return price
    return None


def tariff_next_change(tariff: list[tuple[int, int, float]], minute: int) -> int | None:
    """Minutes from ``minute`` until the next interval edge (None without a tariff)."""
    edges = sorted({e % 1440 for start, end, _p in tariff for e in (start, end)})
    if not edges:
        return None
    later = [e for e in edges if e > minute]
    return (later[0] if later else edges[0] + 1440) - minute


def dew_point(temp: float, rh: float) -> float:
    """Dew point (°C) of air at ``temp`` °C and ``rh`` % (Magnus formula)."""
    gamma = math.log(max(rh, 1.0) / 100) + 17.62 * temp / (243.12 + temp)
    return 243.12 * gamma / (17.62 - gamma)


def damp_reason(
    temp: float | None, rh: float | None, limit: float, cold: float, was: str | None
) -> str | None:
    """Why a room is damp: "humid" (over the limit), "cold" (cold and nearly as humid) or None.

    ``was`` is the reason so far: a damp room stays damp until the humidity is
    clearly lower (or the room clearly warmer), so the state does not flicker.
    """
    if rh is None:
        return was
    slack = MOULD_HYSTERESIS if was else 0.0
    if rh >= limit - (slack if was == "humid" else 0.0):
        return "humid"
    if temp is not None and temp < cold + (1.0 if was else 0.0) and rh >= limit - MOULD_COLD_RH_MARGIN - slack:
        return "cold"
    return None


def airing_minutes(outdoor: float | None) -> int:
    """How long a wide-open window needs: short when it is cold outside."""
    if outdoor is None:
        return 10
    if outdoor < 0:
        return 5
    if outdoor < 10:
        return 10
    return 15


def airing_advice(
    lang: str,
    temp: float | None,
    rh: float | None,
    outdoor_temp: float | None,
    outdoor_rh: float | None,
    min_diff: float,
) -> str:
    """One sentence on airing: now, later (the air outside is as damp), or just how long."""
    minutes = airing_minutes(outdoor_temp)
    if None in (temp, rh, outdoor_temp, outdoor_rh):
        return notify_text("air_any", lang, minutes=minutes)
    inside = absolute_humidity(temp, rh)
    outside = absolute_humidity(outdoor_temp, outdoor_rh)
    if inside - outside >= min_diff:
        return notify_text("air_now", lang, minutes=minutes)
    return notify_text("air_later", lang)


def rooms_to_air(
    rooms: dict[str, tuple[float | None, float | None]],
    outdoor_temp: float | None,
    outdoor_rh: float | None,
    min_rh: float,
    min_diff: float,
) -> tuple[list[str], float | None, float | None]:
    """Humid rooms that airing would dry, with outdoor and worst indoor g/m³.

    ``rooms`` maps a name to (temperature, relative humidity).
    """
    if outdoor_temp is None or outdoor_rh is None:
        return [], None, None
    outside = absolute_humidity(outdoor_temp, outdoor_rh)
    names: list[str] = []
    worst: float | None = None
    for name, (temp, rh) in rooms.items():
        if temp is None or rh is None or rh < min_rh:
            continue
        inside = absolute_humidity(temp, rh)
        if inside - outside >= min_diff:
            names.append(name)
            worst = inside if worst is None else max(worst, inside)
    return names, round(outside, 1), (round(worst, 1) if worst is not None else None)


def learn_rate(previous: float | None, gain: float, hours: float) -> float | None:
    """New heat-up rate (°C/h) from one warm-up, smoothed with the previous one."""
    if hours < 0.25 or gain < 0.5:
        return None
    rate = gain / hours
    if not HEAT_RATE_MIN <= rate <= HEAT_RATE_MAX:
        return None
    if previous:
        rate = 0.7 * previous + 0.3 * rate
    return round(rate, 2)


def add_sample(
    samples: list[list[float]] | None, outdoor: float | None, rate: float, keep: int = HEAT_SAMPLES_KEEP
) -> list[list[float]]:
    """Remember one warm-up as [outdoor °C, rate °C/h], keeping the newest ``keep``."""
    samples = list(samples or [])
    if outdoor is not None:
        samples.append([round(outdoor, 1), round(rate, 2)])
    return samples[-keep:]


def rate_for(samples: list[list[float]] | None, outdoor: float | None, fallback: float) -> float:
    """Heat-up rate expected at an outdoor temperature.

    A house warms up slower when it is cold outside. With enough warm-ups over a
    range of outdoor temperatures a straight line is fitted through them; until
    then (or without an outdoor reading) the smoothed rate is used.
    """
    points = [(float(o), float(r)) for o, r in (samples or [])]
    if outdoor is None or len(points) < HEAT_SAMPLES_MIN:
        return fallback
    xs = [o for o, _ in points]
    if max(xs) - min(xs) < HEAT_SAMPLES_SPREAD:
        return fallback
    mean_x = sum(xs) / len(xs)
    mean_y = sum(r for _, r in points) / len(points)
    var = sum((x - mean_x) ** 2 for x in xs)
    slope = sum((o - mean_x) * (r - mean_y) for o, r in points) / var
    # colder outside never makes a house warm up faster; keep the line sane
    slope = min(max(slope, 0.0), HEAT_SLOPE_MAX)
    # do not reach far beyond the temperatures actually seen
    x = min(max(outdoor, min(xs) - 5.0), max(xs) + 5.0)
    rate = mean_y + slope * (x - mean_x)
    return round(min(max(rate, HEAT_RATE_MIN), HEAT_RATE_MAX), 2)


def parse_forecast(items: Any) -> list[tuple[datetime, float]]:
    """(time, temperature) pairs from a weather.get_forecasts answer, oldest first."""
    points: list[tuple[datetime, float]] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        when = item.get("datetime")
        if isinstance(when, str):
            try:
                when = datetime.fromisoformat(when)
            except ValueError:
                continue
        if not isinstance(when, datetime) or when.tzinfo is None:
            continue
        try:
            temp = float(item.get("temperature"))
        except (TypeError, ValueError):
            continue
        points.append((when, temp))
    points.sort(key=lambda p: p[0])
    return points


def forecast_at(points: list[tuple[datetime, float]], when: datetime) -> float | None:
    """Forecast temperature for the hour around ``when`` (None outside the forecast)."""
    best: tuple[float, float] | None = None
    for start, temp in points:
        gap = abs((start - when).total_seconds())
        if gap <= 5400 and (best is None or gap < best[0]):
            best = (gap, temp)
    return best[1] if best else None


def forecast_window(
    points: list[tuple[datetime, float]], now: datetime, hours: float
) -> list[float]:
    """Forecast temperatures of the hours that start within the next ``hours``."""
    end = now + timedelta(hours=hours)
    return [t for start, t in points if now - timedelta(minutes=59) <= start <= end]


class ArrivalWatcher:
    """Notices someone heading home from proximity distance sensors."""

    def __init__(self) -> None:
        self.farthest: dict[str, float] = {}
        self.until: datetime | None = None
        self.who: str | None = None

    @staticmethod
    def direction_entity(distance_entity: str) -> str:
        if distance_entity.endswith("_distance"):
            return distance_entity[: -len("_distance")] + "_direction_of_travel"
        return distance_entity + "_direction_of_travel"

    @staticmethod
    def to_km(value: Any, unit: str | None) -> float | None:
        try:
            number = float(value)
        except (TypeError, ValueError):
            return None
        return number * _UNIT_TO_KM.get((unit or "km").lower(), 1.0)

    def reset(self) -> None:
        self.farthest.clear()
        self.until = None
        self.who = None

    def update(
        self,
        readings: dict[str, tuple[float | None, str | None]],
        limit_km: float,
        anyone_home: bool | None,
        now: datetime,
    ) -> bool:
        """Feed {sensor: (distance km, direction)}; True while someone is on the way home."""
        if anyone_home is not False:
            self.reset()
            return False
        if self.until is not None and now < self.until:
            return True
        self.until = None
        for entity_id, (km, direction) in readings.items():
            if km is None:
                continue
            farthest = max(self.farthest.get(entity_id, 0.0), km)
            self.farthest[entity_id] = farthest
            heading_home = direction == "towards" if direction else True
            if (
                heading_home
                and km <= limit_km
                and farthest - km >= ARRIVAL_MIN_PROGRESS_KM
            ):
                self.until = now + timedelta(minutes=ARRIVAL_LATCH_MINUTES)
                self.who = entity_id
                return True
        return False


def _slug(text: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in text.lower()).strip("_")


def distance_sensor_for(
    person: str, name: str | None, sensors: list[str], persons: list[str]
) -> str | None:
    """The Proximity distance sensor of a person, matched by name (sensor.home_<name>_distance)."""
    if not sensors:
        return None
    keys = {person.split(".", 1)[-1]}
    if name:
        keys.add(_slug(name))
    for key in filter(None, keys):
        for sensor in sensors:
            if f"_{key}_" in f"_{sensor.split('.', 1)[-1]}_":
                return sensor
    if len(sensors) == 1 and len(persons) == 1:
        return sensors[0]
    return None


def person_status(state: str | None, km: float | None, nearby_km: float, arriving: bool) -> str:
    """home, arriving, nearby, away or unknown for one person."""
    if state in (None, "unavailable", "unknown"):
        return "unknown"
    if state == "home":
        return "home"
    if arriving:
        return "arriving"
    if nearby_km > 0 and km is not None and km <= nearby_km:
        return "nearby"
    return "away"


class WindowDetector:
    """Guesses an open window from a fast drop of a room's temperature.

    Heating, a switched-off AC or the night never cool a room by most of a
    degree in a few minutes; cold air from an open window does.
    """

    def __init__(self) -> None:
        self.history: dict[str, list[tuple[datetime, float]]] = {}
        self.open_since: dict[str, datetime] = {}
        self.lowest: dict[str, float] = {}

    def is_open(self, key: str) -> bool:
        return key in self.open_since

    def update(
        self,
        key: str,
        temp: float | None,
        now: datetime,
        drop: float,
        minutes: float,
        hold_minutes: float,
    ) -> bool:
        """Feed the current temperature of a room; True while a window seems open."""
        if temp is None:
            return self.is_open(key)
        since = self.open_since.get(key)
        if since is not None:
            open_minutes = (now - since).total_seconds() / 60
            lowest = min(self.lowest.get(key, temp), temp)
            self.lowest[key] = lowest
            recovering = temp >= lowest + WINDOW_CLOSED_RISE and open_minutes >= WINDOW_MIN_OPEN_MINUTES
            if recovering or open_minutes >= hold_minutes:
                self.open_since.pop(key, None)
                self.lowest.pop(key, None)
                # start over: closing must be followed by a new drop to count again
                self.history[key] = [(now, temp)]
                return False
            return True
        window = timedelta(minutes=minutes)
        points = [p for p in self.history.get(key, []) if now - p[0] <= window]
        points.append((now, temp))
        self.history[key] = points
        highest = max(v for _, v in points)
        if highest - temp >= drop - 1e-9:
            self.open_since[key] = now
            self.lowest[key] = temp
            return True
        return False

    def forget(self, key: str) -> None:
        self.history.pop(key, None)
        self.open_since.pop(key, None)
        self.lowest.pop(key, None)


# thousands separator of languages that write the decimals after a comma
_THOUSANDS = {"ro": " ", "fr": " ", "hu": " ", "pl": " ",
              "de": ".", "it": ".", "es": ".", "nl": "."}


def _num(value: float, lang: str, digits: int = 1) -> str:
    text = f"{value:,.{digits}f}"
    sep = _THOUSANDS.get(lang[:2].lower())
    if sep is not None:
        text = text.replace(",", "\0").replace(".", ",").replace("\0", sep)
    return text


MESSAGES = {
    "en": {
        "window_title": "HeatWise: window open",
        "window": "Window open in {zone}.",
        "window_lowered": "Window open in {zone}: heating lowered until it is closed.",
        "window_drop": "The temperature in {zone} dropped fast: a window is probably open.",
        "window_drop_lowered": "The temperature in {zone} dropped fast: a window is probably open. Heating lowered until the room warms up again.",
        "offline_title": "HeatWise: device not responding",
        "offline": "{device} has not responded for {minutes} minutes.",
        "online": "{device} responds again.",
        "command_title": "HeatWise: a command did not arrive",
        "command": "{device} still does not show {temp}, sent {attempts} times. Check its connection or batteries.",
        "battery_title": "HeatWise: low battery",
        "battery": "{device}: the battery is low ({level}). Change it soon.",
        "mould_title": "HeatWise: high humidity",
        "mould": "Humidity has been {rh}% in {zone} for {hours} h. {advice} The room will not drop below {temp} until the humidity is down.",
        "mould_alert": "Humidity has been {rh}% in {zone} for {hours} h. {advice}",
        "vent_title": "HeatWise: good time to air",
        "vent": "The air outside is drier ({out} g/m³ of water against {inside} g/m³ in {zones}). Open the windows wide for 5–10 minutes, then close them.",
        "meter_title": "HeatWise: gas meter reading",
        "meter": "No gas meter reading for {days} days. Enter the index in HeatWise (Gas meter reading) so the gas use stays accurate.",
        "report_eff": "Efficiency: {eff} burner hours per degree-day (lower is better)",
        "report_eff_last": "Efficiency: {eff} burner hours per degree-day, last week {last} ({change})",
        "report_title": "HeatWise: this week",
        "report_gas": "Gas: {m3} m³ ({cost} {cur}), burner {hours} h",
        "report_gas_heating": "Gas for heating: {m3} m³ ({cost} {cur}), burner {hours} h",
        "report_hot_water": "Hot water: {m3} m³ of gas ({cost} {cur})",
        "report_ac": "AC electricity: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Electric heaters: {kwh} kWh ({cost} {cur})",
        "report_total": "Total heating: {cost} {cur}",
        "report_last": "Last week: {cost} {cur}",
        "report_empty": "No heating counted this week.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "The ACs saved {cost} {cur}: the same heat from gas would have cost {gas} {cur}",
        "month_ac_lost": "The ACs cost {cost} {cur} more than the same heat from gas ({gas} {cur})",
        "month_per_hdd": "Cost per degree-day: {cost} {cur}, {prev_month} {prev} {cur} ({change}), so {better}",
        "month_per_hdd_first": "Cost per degree-day: {cost} {cur} ({hdd} degree-days)",
        "month_better": "you heated more cheaply for the weather",
        "month_worse": "you heated more expensively for the weather",
        "month_same": "about the same for the weather",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "No heating counted in {month}.",
        "restore_title": "HeatWise: thermostat preset",
        "restore": "{device} is still in the {preset} preset from while HeatWise was not in charge, and HeatWise cannot tell which preset it had before. Choose its preset on the thermostat: HeatWise leaves it as it is.",
        "mould_cold": "{zone} has been cold and damp for {hours} h ({temp_now}, {rh}% humidity): mould can grow on the cold walls. {advice} Keeping the room a little warmer helps too.",
        "air_now": "The air outside is drier now: air the room for {minutes} minutes with the window wide open, then close it.",
        "air_later": "The air outside is damp now, so airing helps little: warm the room a little or run a dehumidifier. HeatWise will tell you when it is a good time to air.",
        "air_any": "Air the room for {minutes} minutes with the window wide open, then close it.",
    },
    "ro": {
        "window_title": "HeatWise: fereastră deschisă",
        "window": "Fereastră deschisă în {zone}.",
        "window_lowered": "Fereastră deschisă în {zone}: încălzirea e redusă până o închizi.",
        "window_drop": "Temperatura în {zone} a scăzut brusc: probabil e o fereastră deschisă.",
        "window_drop_lowered": "Temperatura în {zone} a scăzut brusc: probabil e o fereastră deschisă. Încălzirea e redusă până se încălzește din nou camera.",
        "offline_title": "HeatWise: dispozitiv care nu răspunde",
        "offline": "{device} nu mai răspunde de {minutes} minute.",
        "online": "{device} răspunde din nou.",
        "command_title": "HeatWise: o comandă nu a ajuns",
        "command": "{device} tot nu arată {temp}, trimisă de {attempts} ori. Verifică legătura sau bateriile.",
        "battery_title": "HeatWise: baterie descărcată",
        "battery": "{device}: bateria e pe terminate ({level}). Schimb-o curând.",
        "mould_title": "HeatWise: umiditate mare",
        "mould": "Umiditatea e {rh}% în {zone} de {hours} h. {advice} Camera nu coboară sub {temp} până scade umiditatea.",
        "mould_alert": "Umiditatea e {rh}% în {zone} de {hours} h. {advice}",
        "vent_title": "HeatWise: e momentul să aerisești",
        "vent": "Aerul de afară e mai uscat ({out} g/m³ apă față de {inside} g/m³ în {zones}). Deschide geamurile larg 5–10 minute, apoi închide-le.",
        "meter_title": "HeatWise: indexul de gaz",
        "meter": "Nicio citire a contorului de gaz de {days} zile. Trece indexul în HeatWise (Index contor gaz), ca să rămână corect consumul.",
        "report_eff": "Eficiență: {eff} ore de arzător pe grad-zi (mai puțin e mai bine)",
        "report_eff_last": "Eficiență: {eff} ore de arzător pe grad-zi, săptămâna trecută {last} ({change})",
        "report_title": "HeatWise: săptămâna aceasta",
        "report_gas": "Gaz: {m3} m³ ({cost} {cur}), arzătorul a mers {hours} h",
        "report_gas_heating": "Gaz pentru încălzire: {m3} m³ ({cost} {cur}), arzătorul a mers {hours} h",
        "report_hot_water": "Apă caldă: {m3} m³ gaz ({cost} {cur})",
        "report_ac": "Curent AC: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Calorifere electrice: {kwh} kWh ({cost} {cur})",
        "report_total": "Total încălzire: {cost} {cur}",
        "report_last": "Săptămâna trecută: {cost} {cur}",
        "report_empty": "Nicio încălzire numărată săptămâna aceasta.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "AC-urile au economisit {cost} {cur}: aceeași căldură din gaz ar fi costat {gas} {cur}",
        "month_ac_lost": "AC-urile au costat cu {cost} {cur} mai mult decât aceeași căldură din gaz ({gas} {cur})",
        "month_per_hdd": "Cost pe grad-zi: {cost} {cur}, în {prev_month} {prev} {cur} ({change}), deci {better}",
        "month_per_hdd_first": "Cost pe grad-zi: {cost} {cur} ({hdd} grade-zi)",
        "month_better": "ai încălzit mai ieftin pentru vremea de afară",
        "month_worse": "ai încălzit mai scump pentru vremea de afară",
        "month_same": "cam la fel pentru vremea de afară",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Nicio încălzire numărată în {month}.",
        "restore_title": "HeatWise: presetarea termostatului",
        "restore": "{device} a rămas pe presetarea {preset}, pusă cât HeatWise nu a controlat încălzirea, iar HeatWise nu știe ce presetare avea înainte. Alege presetarea din termostat: HeatWise o lasă cum e.",
        "mould_cold": "{zone} e rece și umedă de {hours} h ({temp_now}, umiditate {rh}%): pe pereții reci poate apărea mucegai. {advice} Ajută și să ții camera puțin mai caldă.",
        "air_now": "Aerul de afară e mai uscat acum: aerisește camera {minutes} minute cu geamul larg deschis, apoi închide-l.",
        "air_later": "Aerul de afară e umed acum, deci aerisirea ajută puțin: încălzește puțin camera sau pornește un dezumidificator. HeatWise îți spune când e un moment bun de aerisit.",
        "air_any": "Aerisește camera {minutes} minute cu geamul larg deschis, apoi închide-l.",
    },
    "de": {
        "window_title": "HeatWise: Fenster offen",
        "window": "Fenster offen in {zone}.",
        "window_lowered": "Fenster offen in {zone}: Heizung abgesenkt, bis es geschlossen ist.",
        "window_drop": "Die Temperatur in {zone} ist schnell gefallen: wahrscheinlich ist ein Fenster offen.",
        "window_drop_lowered": "Die Temperatur in {zone} ist schnell gefallen: wahrscheinlich ist ein Fenster offen. Heizung abgesenkt, bis sich der Raum wieder erwärmt.",
        "offline_title": "HeatWise: Gerät reagiert nicht",
        "offline": "{device} reagiert seit {minutes} Minuten nicht.",
        "online": "{device} reagiert wieder.",
        "command_title": "HeatWise: ein Befehl ist nicht angekommen",
        "command": "{device} zeigt immer noch nicht {temp}, {attempts}-mal gesendet. Prüfe die Verbindung oder die Batterien.",
        "battery_title": "HeatWise: Batterie schwach",
        "battery": "{device}: die Batterie ist schwach ({level}). Bald wechseln.",
        "mould_title": "HeatWise: hohe Feuchtigkeit",
        "mould": "Die Feuchtigkeit liegt seit {hours} h bei {rh} % in {zone}. {advice} Der Raum fällt nicht unter {temp}, bis die Feuchtigkeit gesunken ist.",
        "mould_alert": "Die Feuchtigkeit liegt seit {hours} h bei {rh} % in {zone}. {advice}",
        "vent_title": "HeatWise: gute Zeit zum Lüften",
        "vent": "Die Luft draußen ist trockener ({out} g/m³ Wasser gegen {inside} g/m³ in {zones}). Öffne die Fenster 5–10 Minuten weit und schließe sie dann.",
        "meter_title": "HeatWise: Gaszählerstand",
        "meter": "Seit {days} Tagen kein Gaszählerstand. Gib den Stand in HeatWise ein (Gaszählerstand), damit der Gasverbrauch genau bleibt.",
        "report_eff": "Effizienz: {eff} Brennerstunden pro Gradtag (weniger ist besser)",
        "report_eff_last": "Effizienz: {eff} Brennerstunden pro Gradtag, letzte Woche {last} ({change})",
        "report_title": "HeatWise: diese Woche",
        "report_gas": "Gas: {m3} m³ ({cost} {cur}), Brenner {hours} h",
        "report_gas_heating": "Gas zum Heizen: {m3} m³ ({cost} {cur}), Brenner {hours} h",
        "report_hot_water": "Warmwasser: {m3} m³ Gas ({cost} {cur})",
        "report_ac": "Strom Klimaanlage: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Elektroheizungen: {kwh} kWh ({cost} {cur})",
        "report_total": "Heizung gesamt: {cost} {cur}",
        "report_last": "Letzte Woche: {cost} {cur}",
        "report_empty": "Diese Woche keine Heizung gezählt.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "Die Klimaanlagen haben {cost} {cur} gespart: dieselbe Wärme aus Gas hätte {gas} {cur} gekostet",
        "month_ac_lost": "Die Klimaanlagen haben {cost} {cur} mehr gekostet als dieselbe Wärme aus Gas ({gas} {cur})",
        "month_per_hdd": "Kosten pro Gradtag: {cost} {cur}, {prev_month} {prev} {cur} ({change}), also {better}",
        "month_per_hdd_first": "Kosten pro Gradtag: {cost} {cur} ({hdd} Gradtage)",
        "month_better": "für das Wetter günstiger geheizt",
        "month_worse": "für das Wetter teurer geheizt",
        "month_same": "für das Wetter etwa gleich",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Im {month} keine Heizung gezählt.",
        "restore_title": "HeatWise: Voreinstellung des Thermostats",
        "restore": "{device} ist noch in der Voreinstellung {preset} aus der Zeit, als HeatWise nicht gesteuert hat, und HeatWise weiß nicht, welche Voreinstellung es vorher hatte. Wähle die Voreinstellung am Thermostat: HeatWise lässt sie, wie sie ist.",
        "mould_cold": "{zone} ist seit {hours} h kalt und feucht ({temp_now}, {rh} % Feuchtigkeit): An den kalten Wänden kann Schimmel wachsen. {advice} Den Raum etwas wärmer zu halten hilft auch.",
        "air_now": "Die Luft draußen ist jetzt trockener: Lüfte den Raum {minutes} Minuten mit weit offenem Fenster und schließe es dann.",
        "air_later": "Die Luft draußen ist gerade feucht, Lüften hilft wenig: Heize den Raum etwas mehr oder nutze einen Luftentfeuchter. HeatWise sagt dir, wann Lüften sich lohnt.",
        "air_any": "Lüfte den Raum {minutes} Minuten mit weit offenem Fenster und schließe es dann.",
    },
    "fr": {
        "window_title": "HeatWise : fenêtre ouverte",
        "window": "Fenêtre ouverte dans {zone}.",
        "window_lowered": "Fenêtre ouverte dans {zone} : chauffage abaissé jusqu'à sa fermeture.",
        "window_drop": "La température dans {zone} a chuté rapidement : une fenêtre est probablement ouverte.",
        "window_drop_lowered": "La température dans {zone} a chuté rapidement : une fenêtre est probablement ouverte. Chauffage abaissé jusqu'à ce que la pièce se réchauffe.",
        "offline_title": "HeatWise : appareil qui ne répond pas",
        "offline": "{device} ne répond plus depuis {minutes} minutes.",
        "online": "{device} répond de nouveau.",
        "command_title": "HeatWise : une commande n'est pas arrivée",
        "command": "{device} n'affiche toujours pas {temp}, envoyé {attempts} fois. Vérifiez sa connexion ou ses piles.",
        "battery_title": "HeatWise : pile faible",
        "battery": "{device} : la pile est faible ({level}). Changez-la bientôt.",
        "mould_title": "HeatWise : humidité élevée",
        "mould": "L'humidité est à {rh} % dans {zone} depuis {hours} h. {advice} La pièce ne descendra pas sous {temp} tant que l'humidité n'aura pas baissé.",
        "mould_alert": "L'humidité est à {rh} % dans {zone} depuis {hours} h. {advice}",
        "vent_title": "HeatWise : bon moment pour aérer",
        "vent": "L'air extérieur est plus sec ({out} g/m³ d'eau contre {inside} g/m³ dans {zones}). Ouvrez grand les fenêtres 5 à 10 minutes, puis refermez-les.",
        "meter_title": "HeatWise : relevé du compteur de gaz",
        "meter": "Aucun relevé du compteur de gaz depuis {days} jours. Saisissez l'index dans HeatWise (Relevé du compteur de gaz) pour que la consommation reste exacte.",
        "report_eff": "Efficacité : {eff} heures de brûleur par degré-jour (moins, c'est mieux)",
        "report_eff_last": "Efficacité : {eff} heures de brûleur par degré-jour, semaine dernière {last} ({change})",
        "report_title": "HeatWise : cette semaine",
        "report_gas": "Gaz : {m3} m³ ({cost} {cur}), brûleur {hours} h",
        "report_gas_heating": "Gaz pour le chauffage : {m3} m³ ({cost} {cur}), brûleur {hours} h",
        "report_hot_water": "Eau chaude : {m3} m³ de gaz ({cost} {cur})",
        "report_ac": "Électricité clim : {kwh} kWh ({cost} {cur})",
        "report_heaters": "Radiateurs électriques : {kwh} kWh ({cost} {cur})",
        "report_total": "Chauffage total : {cost} {cur}",
        "report_last": "Semaine dernière : {cost} {cur}",
        "report_empty": "Aucun chauffage compté cette semaine.",
        "month_title": "HeatWise : {month}",
        "month_ac_saved": "Les climatiseurs ont économisé {cost} {cur} : la même chaleur au gaz aurait coûté {gas} {cur}",
        "month_ac_lost": "Les climatiseurs ont coûté {cost} {cur} de plus que la même chaleur au gaz ({gas} {cur})",
        "month_per_hdd": "Coût par degré-jour : {cost} {cur}, {prev_month} {prev} {cur} ({change}), donc {better}",
        "month_per_hdd_first": "Coût par degré-jour : {cost} {cur} ({hdd} degrés-jours)",
        "month_better": "vous avez chauffé moins cher pour la météo",
        "month_worse": "vous avez chauffé plus cher pour la météo",
        "month_same": "à peu près pareil pour la météo",
        "month_prev": "{prev_month} : {cost} {cur}",
        "month_empty": "Aucun chauffage compté en {month}.",
        "restore_title": "HeatWise : préréglage du thermostat",
        "restore": "{device} est toujours sur le préréglage {preset} mis pendant que HeatWise ne pilotait pas, et HeatWise ne sait pas quel préréglage il avait avant. Choisissez son préréglage sur le thermostat : HeatWise le laisse tel quel.",
        "mould_cold": "{zone} est froide et humide depuis {hours} h ({temp_now}, {rh} % d'humidité) : la moisissure peut se former sur les murs froids. {advice} Garder la pièce un peu plus chaude aide aussi.",
        "air_now": "L'air extérieur est plus sec maintenant : aérez la pièce {minutes} minutes, fenêtre grande ouverte, puis refermez.",
        "air_later": "L'air extérieur est humide en ce moment, aérer aide peu : chauffez un peu plus la pièce ou utilisez un déshumidificateur. HeatWise vous dira quand il est bon d'aérer.",
        "air_any": "Aérez la pièce {minutes} minutes, fenêtre grande ouverte, puis refermez.",
    },
    "hu": {
        "window_title": "HeatWise: nyitott ablak",
        "window": "Nyitott ablak: {zone}.",
        "window_lowered": "Nyitott ablak: {zone}. A fűtés csökkentve, amíg be nem zárod.",
        "window_drop": "Gyorsan esett a hőmérséklet itt: {zone}. Valószínűleg nyitva van egy ablak.",
        "window_drop_lowered": "Gyorsan esett a hőmérséklet itt: {zone}. Valószínűleg nyitva van egy ablak. A fűtés csökkentve, amíg a szoba újra melegedni kezd.",
        "offline_title": "HeatWise: az eszköz nem válaszol",
        "offline": "{device} {minutes} perce nem válaszol.",
        "online": "{device} újra válaszol.",
        "command_title": "HeatWise: egy parancs nem érkezett meg",
        "command": "{device} még mindig nem mutatja ezt: {temp}, {attempts} alkalommal elküldve. Ellenőrizd a kapcsolatot vagy az elemeket.",
        "battery_title": "HeatWise: gyenge elem",
        "battery": "{device}: az elem gyenge ({level}). Cseréld hamarosan.",
        "mould_title": "HeatWise: magas páratartalom",
        "mould": "A páratartalom {hours} órája {rh} % itt: {zone}. {advice} A szoba nem megy {temp} alá, amíg a páratartalom nem csökken.",
        "mould_alert": "A páratartalom {hours} órája {rh} % itt: {zone}. {advice}",
        "vent_title": "HeatWise: jó idő a szellőztetésre",
        "vent": "Kint szárazabb a levegő ({out} g/m³ víz, szemben a bent mért {inside} g/m³-rel: {zones}). Nyisd ki az ablakokat 5–10 percre, aztán csukd be őket.",
        "meter_title": "HeatWise: gázóra-leolvasás",
        "meter": "{days} napja nincs gázóra-leolvasás. Írd be az állást a HeatWise-ban (Gázóra-leolvasás), hogy a gázfogyasztás pontos maradjon.",
        "report_eff": "Hatékonyság: {eff} égőóra fokonnaponként (a kevesebb a jobb)",
        "report_eff_last": "Hatékonyság: {eff} égőóra fokonnaponként, múlt héten {last} ({change})",
        "report_title": "HeatWise: ez a hét",
        "report_gas": "Gáz: {m3} m³ ({cost} {cur}), égő {hours} óra",
        "report_gas_heating": "Gáz fűtésre: {m3} m³ ({cost} {cur}), égő {hours} óra",
        "report_hot_water": "Melegvíz: {m3} m³ gáz ({cost} {cur})",
        "report_ac": "Klíma áram: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Elektromos fűtőtestek: {kwh} kWh ({cost} {cur})",
        "report_total": "Fűtés összesen: {cost} {cur}",
        "report_last": "Múlt hét: {cost} {cur}",
        "report_empty": "Ezen a héten nem volt számolt fűtés.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "A klímák {cost} {cur} összeget spóroltak: ugyanez a hő gázból {gas} {cur} lett volna",
        "month_ac_lost": "A klímák {cost} {cur} összeggel többe kerültek, mint ugyanez a hő gázból ({gas} {cur})",
        "month_per_hdd": "Költség fokonnaponként: {cost} {cur}, {prev_month}: {prev} {cur} ({change}), tehát {better}",
        "month_per_hdd_first": "Költség fokonnaponként: {cost} {cur} ({hdd} fokonnap)",
        "month_better": "az időjáráshoz képest olcsóbban fűtöttél",
        "month_worse": "az időjáráshoz képest drágábban fűtöttél",
        "month_same": "az időjáráshoz képest nagyjából ugyanannyi",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Nem volt számolt fűtés: {month}.",
        "restore_title": "HeatWise: termosztát előbeállítás",
        "restore": "{device} még a(z) {preset} előbeállításban van abból az időből, amikor nem a HeatWise irányított, és a HeatWise nem tudja, milyen előbeállítás volt előtte. Válaszd ki az előbeállítást a termosztáton: a HeatWise úgy hagyja.",
        "mould_cold": "{zone} {hours} órája hideg és nyirkos ({temp_now}, {rh} % páratartalom): a hideg falakon penész nőhet. {advice} Az is segít, ha kicsit melegebben tartod a szobát.",
        "air_now": "Kint most szárazabb a levegő: szellőztess {minutes} percig tárt ablakkal, aztán csukd be.",
        "air_later": "Kint most nyirkos a levegő, a szellőztetés keveset segít: fűtsd kicsit jobban a szobát, vagy kapcsolj be párátlanítót. A HeatWise szól, mikor érdemes szellőztetni.",
        "air_any": "Szellőztess {minutes} percig tárt ablakkal, aztán csukd be.",
    },
    "it": {
        "window_title": "HeatWise: finestra aperta",
        "window": "Finestra aperta in {zone}.",
        "window_lowered": "Finestra aperta in {zone}: riscaldamento abbassato finché non la chiudi.",
        "window_drop": "La temperatura in {zone} è scesa in fretta: probabilmente c'è una finestra aperta.",
        "window_drop_lowered": "La temperatura in {zone} è scesa in fretta: probabilmente c'è una finestra aperta. Riscaldamento abbassato finché la stanza non si riscalda.",
        "offline_title": "HeatWise: dispositivo che non risponde",
        "offline": "{device} non risponde da {minutes} minuti.",
        "online": "{device} risponde di nuovo.",
        "command_title": "HeatWise: un comando non è arrivato",
        "command": "{device} non mostra ancora {temp}, inviato {attempts} volte. Controlla la connessione o le batterie.",
        "battery_title": "HeatWise: batteria scarica",
        "battery": "{device}: la batteria è scarica ({level}). Cambiala presto.",
        "mould_title": "HeatWise: umidità alta",
        "mould": "L'umidità è al {rh} % in {zone} da {hours} h. {advice} La stanza non scenderà sotto {temp} finché l'umidità non cala.",
        "mould_alert": "L'umidità è al {rh} % in {zone} da {hours} h. {advice}",
        "vent_title": "HeatWise: momento giusto per arieggiare",
        "vent": "L'aria fuori è più secca ({out} g/m³ di acqua contro {inside} g/m³ in {zones}). Spalanca le finestre per 5–10 minuti, poi chiudile.",
        "meter_title": "HeatWise: lettura del contatore del gas",
        "meter": "Nessuna lettura del contatore del gas da {days} giorni. Inserisci la lettura in HeatWise (Lettura contatore gas) perché il consumo resti preciso.",
        "report_eff": "Efficienza: {eff} ore di bruciatore per grado-giorno (meno è meglio)",
        "report_eff_last": "Efficienza: {eff} ore di bruciatore per grado-giorno, settimana scorsa {last} ({change})",
        "report_title": "HeatWise: questa settimana",
        "report_gas": "Gas: {m3} m³ ({cost} {cur}), bruciatore {hours} h",
        "report_gas_heating": "Gas per il riscaldamento: {m3} m³ ({cost} {cur}), bruciatore {hours} h",
        "report_hot_water": "Acqua calda: {m3} m³ di gas ({cost} {cur})",
        "report_ac": "Elettricità clima: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Radiatori elettrici: {kwh} kWh ({cost} {cur})",
        "report_total": "Riscaldamento totale: {cost} {cur}",
        "report_last": "Settimana scorsa: {cost} {cur}",
        "report_empty": "Nessun riscaldamento conteggiato questa settimana.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "I condizionatori hanno risparmiato {cost} {cur}: lo stesso calore dal gas sarebbe costato {gas} {cur}",
        "month_ac_lost": "I condizionatori sono costati {cost} {cur} in più dello stesso calore dal gas ({gas} {cur})",
        "month_per_hdd": "Costo per grado-giorno: {cost} {cur}, {prev_month} {prev} {cur} ({change}), quindi {better}",
        "month_per_hdd_first": "Costo per grado-giorno: {cost} {cur} ({hdd} gradi-giorno)",
        "month_better": "hai scaldato spendendo meno per il meteo",
        "month_worse": "hai scaldato spendendo di più per il meteo",
        "month_same": "più o meno uguale per il meteo",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Nessun riscaldamento conteggiato a {month}.",
        "restore_title": "HeatWise: preset del termostato",
        "restore": "{device} è ancora nel preset {preset} impostato mentre HeatWise non comandava, e HeatWise non sa quale preset avesse prima. Scegli il preset sul termostato: HeatWise lo lascia com'è.",
        "mould_cold": "{zone} è fredda e umida da {hours} h ({temp_now}, umidità {rh} %): sulle pareti fredde può crescere la muffa. {advice} Aiuta anche tenere la stanza un po' più calda.",
        "air_now": "Ora l'aria fuori è più secca: arieggia la stanza per {minutes} minuti con la finestra spalancata, poi chiudila.",
        "air_later": "Ora l'aria fuori è umida, arieggiare serve a poco: scalda un po' di più la stanza o usa un deumidificatore. HeatWise ti dirà quando conviene arieggiare.",
        "air_any": "Arieggia la stanza per {minutes} minuti con la finestra spalancata, poi chiudila.",
    },
    "es": {
        "window_title": "HeatWise: ventana abierta",
        "window": "Ventana abierta en {zone}.",
        "window_lowered": "Ventana abierta en {zone}: calefacción bajada hasta que se cierre.",
        "window_drop": "La temperatura en {zone} bajó rápido: probablemente hay una ventana abierta.",
        "window_drop_lowered": "La temperatura en {zone} bajó rápido: probablemente hay una ventana abierta. Calefacción bajada hasta que la habitación vuelva a calentarse.",
        "offline_title": "HeatWise: dispositivo que no responde",
        "offline": "{device} no responde desde hace {minutes} minutos.",
        "online": "{device} vuelve a responder.",
        "command_title": "HeatWise: una orden no llegó",
        "command": "{device} sigue sin mostrar {temp}, enviada {attempts} veces. Revisa su conexión o las pilas.",
        "battery_title": "HeatWise: batería baja",
        "battery": "{device}: la batería está baja ({level}). Cámbiala pronto.",
        "mould_title": "HeatWise: humedad alta",
        "mould": "La humedad lleva {hours} h en {rh} % en {zone}. {advice} No bajará de {temp} hasta que baje la humedad.",
        "mould_alert": "La humedad lleva {hours} h en {rh} % en {zone}. {advice}",
        "vent_title": "HeatWise: buen momento para ventilar",
        "vent": "El aire de fuera es más seco ({out} g/m³ de agua frente a {inside} g/m³ en {zones}). Abre bien las ventanas 5–10 minutos y luego ciérralas.",
        "meter_title": "HeatWise: lectura del contador de gas",
        "meter": "Ninguna lectura del contador de gas desde hace {days} días. Introduce la lectura en HeatWise (Lectura del contador de gas) para que el consumo siga siendo exacto.",
        "report_eff": "Eficiencia: {eff} horas de quemador por grado-día (menos es mejor)",
        "report_eff_last": "Eficiencia: {eff} horas de quemador por grado-día, la semana pasada {last} ({change})",
        "report_title": "HeatWise: esta semana",
        "report_gas": "Gas: {m3} m³ ({cost} {cur}), quemador {hours} h",
        "report_gas_heating": "Gas para calefacción: {m3} m³ ({cost} {cur}), quemador {hours} h",
        "report_hot_water": "Agua caliente: {m3} m³ de gas ({cost} {cur})",
        "report_ac": "Electricidad del aire: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Radiadores eléctricos: {kwh} kWh ({cost} {cur})",
        "report_total": "Calefacción total: {cost} {cur}",
        "report_last": "Semana pasada: {cost} {cur}",
        "report_empty": "No se ha contado calefacción esta semana.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "Los aires acondicionados ahorraron {cost} {cur}: el mismo calor con gas habría costado {gas} {cur}",
        "month_ac_lost": "Los aires acondicionados costaron {cost} {cur} más que el mismo calor con gas ({gas} {cur})",
        "month_per_hdd": "Coste por grado-día: {cost} {cur}, {prev_month} {prev} {cur} ({change}), así que {better}",
        "month_per_hdd_first": "Coste por grado-día: {cost} {cur} ({hdd} grados-día)",
        "month_better": "calentaste más barato para el tiempo que hizo",
        "month_worse": "calentaste más caro para el tiempo que hizo",
        "month_same": "más o menos igual para el tiempo que hizo",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "No se ha contado calefacción en {month}.",
        "restore_title": "HeatWise: preajuste del termostato",
        "restore": "{device} sigue en el preajuste {preset} puesto mientras HeatWise no tenía el control, y HeatWise no sabe qué preajuste tenía antes. Elige el preajuste en el termostato: HeatWise lo deja como está.",
        "mould_cold": "{zone} lleva {hours} h fría y húmeda ({temp_now}, {rh} % de humedad): puede salir moho en las paredes frías. {advice} Mantenerla un poco más caliente también ayuda.",
        "air_now": "El aire de fuera está más seco ahora: ventila la habitación {minutes} minutos con la ventana abierta del todo y luego ciérrala.",
        "air_later": "El aire de fuera está húmedo ahora y ventilar ayuda poco: calienta un poco más la habitación o usa un deshumidificador. HeatWise te avisará cuando sea buen momento para ventilar.",
        "air_any": "Ventila la habitación {minutes} minutos con la ventana abierta del todo y luego ciérrala.",
    },
    "pl": {
        "window_title": "HeatWise: otwarte okno",
        "window": "Otwarte okno: {zone}.",
        "window_lowered": "Otwarte okno: {zone}. Ogrzewanie obniżone do zamknięcia.",
        "window_drop": "Temperatura szybko spadła ({zone}): prawdopodobnie otwarte jest okno.",
        "window_drop_lowered": "Temperatura szybko spadła ({zone}): prawdopodobnie otwarte jest okno. Ogrzewanie obniżone, dopóki pokój znów się nie nagrzeje.",
        "offline_title": "HeatWise: urządzenie nie odpowiada",
        "offline": "{device} nie odpowiada od {minutes} minut.",
        "online": "{device} znów odpowiada.",
        "command_title": "HeatWise: polecenie nie dotarło",
        "command": "{device} wciąż nie pokazuje {temp}, wysłano {attempts} razy. Sprawdź połączenie lub baterie.",
        "battery_title": "HeatWise: słaba bateria",
        "battery": "{device}: bateria jest słaba ({level}). Wymień ją wkrótce.",
        "mould_title": "HeatWise: wysoka wilgotność",
        "mould": "Wilgotność wynosi {rh}% ({zone}) od {hours} h. {advice} Nie spadnie poniżej {temp}, dopóki wilgotność nie spadnie.",
        "mould_alert": "Wilgotność wynosi {rh}% ({zone}) od {hours} h. {advice}",
        "vent_title": "HeatWise: dobry moment na wietrzenie",
        "vent": "Powietrze na zewnątrz jest suchsze ({out} g/m³ wody wobec {inside} g/m³: {zones}). Otwórz szeroko okna na 5–10 minut, potem je zamknij.",
        "meter_title": "HeatWise: odczyt licznika gazu",
        "meter": "Brak odczytu licznika gazu od {days} dni. Wpisz stan w HeatWise (Odczyt licznika gazu), aby zużycie gazu pozostało dokładne.",
        "report_eff": "Sprawność: {eff} godzin palnika na stopniodzień (mniej znaczy lepiej)",
        "report_eff_last": "Sprawność: {eff} godzin palnika na stopniodzień, w zeszłym tygodniu {last} ({change})",
        "report_title": "HeatWise: ten tydzień",
        "report_gas": "Gaz: {m3} m³ ({cost} {cur}), palnik {hours} h",
        "report_gas_heating": "Gaz na ogrzewanie: {m3} m³ ({cost} {cur}), palnik {hours} h",
        "report_hot_water": "Ciepła woda: {m3} m³ gazu ({cost} {cur})",
        "report_ac": "Prąd klimatyzatorów: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Grzejniki elektryczne: {kwh} kWh ({cost} {cur})",
        "report_total": "Ogrzewanie łącznie: {cost} {cur}",
        "report_last": "Zeszły tydzień: {cost} {cur}",
        "report_empty": "W tym tygodniu nie policzono ogrzewania.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "Klimatyzatory zaoszczędziły {cost} {cur}: to samo ciepło z gazu kosztowałoby {gas} {cur}",
        "month_ac_lost": "Klimatyzatory kosztowały o {cost} {cur} więcej niż to samo ciepło z gazu ({gas} {cur})",
        "month_per_hdd": "Koszt na stopniodzień: {cost} {cur}, {prev_month}: {prev} {cur} ({change}), więc {better}",
        "month_per_hdd_first": "Koszt na stopniodzień: {cost} {cur} ({hdd} stopniodni)",
        "month_better": "ogrzewanie wyszło taniej jak na pogodę",
        "month_worse": "ogrzewanie wyszło drożej jak na pogodę",
        "month_same": "mniej więcej tak samo jak na pogodę",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Nie policzono ogrzewania: {month}.",
        "restore_title": "HeatWise: tryb termostatu",
        "restore": "{device} wciąż jest w trybie {preset} ustawionym, gdy HeatWise nie sterował, a HeatWise nie wie, jaki tryb był wcześniej. Wybierz tryb na termostacie: HeatWise zostawi go bez zmian.",
        "mould_cold": "{zone}: od {hours} h jest zimno i wilgotno ({temp_now}, wilgotność {rh}%), na zimnych ścianach może rosnąć pleśń. {advice} Pomaga też trzymać pokój trochę cieplej.",
        "air_now": "Powietrze na zewnątrz jest teraz suchsze: przewietrz pokój przez {minutes} minut przy szeroko otwartym oknie, potem je zamknij.",
        "air_later": "Powietrze na zewnątrz jest teraz wilgotne, wietrzenie niewiele da: ogrzej pokój trochę bardziej albo włącz osuszacz. HeatWise powie ci, kiedy warto wietrzyć.",
        "air_any": "Przewietrz pokój przez {minutes} minut przy szeroko otwartym oknie, potem je zamknij.",
    },
    "nl": {
        "window_title": "HeatWise: raam open",
        "window": "Raam open in {zone}.",
        "window_lowered": "Raam open in {zone}: verwarming lager tot het dicht is.",
        "window_drop": "De temperatuur in {zone} is snel gedaald: waarschijnlijk staat er een raam open.",
        "window_drop_lowered": "De temperatuur in {zone} is snel gedaald: waarschijnlijk staat er een raam open. Verwarming lager tot de kamer weer opwarmt.",
        "offline_title": "HeatWise: apparaat reageert niet",
        "offline": "{device} reageert al {minutes} minuten niet.",
        "online": "{device} reageert weer.",
        "command_title": "HeatWise: een opdracht is niet aangekomen",
        "command": "{device} toont nog steeds geen {temp}, {attempts} keer verstuurd. Controleer de verbinding of de batterijen.",
        "battery_title": "HeatWise: batterij bijna leeg",
        "battery": "{device}: de batterij is bijna leeg ({level}). Vervang hem binnenkort.",
        "mould_title": "HeatWise: hoge vochtigheid",
        "mould": "De vochtigheid is al {hours} uur {rh}% in {zone}. {advice} Ze zakt niet onder {temp} tot de vochtigheid omlaag is.",
        "mould_alert": "De vochtigheid is al {hours} uur {rh}% in {zone}. {advice}",
        "vent_title": "HeatWise: goed moment om te luchten",
        "vent": "De lucht buiten is droger ({out} g/m³ water tegen {inside} g/m³ in {zones}). Zet de ramen 5–10 minuten wijd open en doe ze daarna dicht.",
        "meter_title": "HeatWise: gasmeterstand",
        "meter": "Al {days} dagen geen gasmeterstand. Voer de stand in HeatWise in (Gasmeterstand), zodat het gasverbruik klopt.",
        "report_eff": "Efficiëntie: {eff} branderuren per graaddag (minder is beter)",
        "report_eff_last": "Efficiëntie: {eff} branderuren per graaddag, vorige week {last} ({change})",
        "report_title": "HeatWise: deze week",
        "report_gas": "Gas: {m3} m³ ({cost} {cur}), brander {hours} uur",
        "report_gas_heating": "Gas voor verwarming: {m3} m³ ({cost} {cur}), brander {hours} uur",
        "report_hot_water": "Warm water: {m3} m³ gas ({cost} {cur})",
        "report_ac": "Stroom airco: {kwh} kWh ({cost} {cur})",
        "report_heaters": "Elektrische kachels: {kwh} kWh ({cost} {cur})",
        "report_total": "Verwarming totaal: {cost} {cur}",
        "report_last": "Vorige week: {cost} {cur}",
        "report_empty": "Deze week geen verwarming geteld.",
        "month_title": "HeatWise: {month}",
        "month_ac_saved": "De airco's bespaarden {cost} {cur}: dezelfde warmte uit gas had {gas} {cur} gekost",
        "month_ac_lost": "De airco's kostten {cost} {cur} meer dan dezelfde warmte uit gas ({gas} {cur})",
        "month_per_hdd": "Kosten per graaddag: {cost} {cur}, {prev_month} {prev} {cur} ({change}), dus {better}",
        "month_per_hdd_first": "Kosten per graaddag: {cost} {cur} ({hdd} graaddagen)",
        "month_better": "je verwarmde goedkoper voor het weer",
        "month_worse": "je verwarmde duurder voor het weer",
        "month_same": "ongeveer gelijk voor het weer",
        "month_prev": "{prev_month}: {cost} {cur}",
        "month_empty": "Geen verwarming geteld in {month}.",
        "restore_title": "HeatWise: voorinstelling van de thermostaat",
        "restore": "{device} staat nog op de voorinstelling {preset} uit de tijd dat HeatWise niet regelde, en HeatWise weet niet welke voorinstelling hij daarvoor had. Kies de voorinstelling op de thermostaat: HeatWise laat hem zoals hij is.",
        "mould_cold": "{zone} is al {hours} uur koud en vochtig ({temp_now}, {rh}% vochtigheid): op de koude muren kan schimmel groeien. {advice} De kamer iets warmer houden helpt ook.",
        "air_now": "De lucht buiten is nu droger: lucht de kamer {minutes} minuten met het raam wijd open en doe het daarna dicht.",
        "air_later": "De lucht buiten is nu vochtig, luchten helpt weinig: verwarm de kamer iets meer of zet een ontvochtiger aan. HeatWise laat weten wanneer luchten zin heeft.",
        "air_any": "Lucht de kamer {minutes} minuten met het raam wijd open en doe het daarna dicht.",
    },
}


MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
    "ro": ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august",
           "septembrie", "octombrie", "noiembrie", "decembrie"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "hu": ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "pl": ["styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień", "październik", "listopad", "grudzień"],
    "nl": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"],
}

# how a month and its year are written, when not "<month> <year>"
MONTH_FORMAT = {
    "hu": "{year}. {month}",
    "es": "{month} de {year}",
}


def month_name(key: str | None, lang: str) -> str:
    """Name of a month from its "YYYY-MM" key, e.g. "November 2026"."""
    try:
        year, month = (int(p) for p in (key or "").split("-"))
        lang = lang[:2].lower()
        names = MONTHS.get(lang, MONTHS["en"])
        return MONTH_FORMAT.get(lang, "{month} {year}").format(month=names[month - 1], year=year)
    except (ValueError, IndexError):
        return key or ""


def notify_text(key: str, lang: str, **values: Any) -> str:
    table = MESSAGES.get(lang[:2].lower(), MESSAGES["en"])
    return table.get(key, MESSAGES["en"][key]).format(**values)


def _heating_total(
    values: dict[str, float], has_gas: bool, has_ac: bool, has_hot_water: bool, has_heaters: bool = False
) -> float:
    total = values.get("heater_cost", 0.0) if has_heaters else 0.0
    if has_gas:
        total += values.get("gas_cost", 0.0)
        if has_hot_water:
            total -= values.get("dhw_cost", 0.0)
    if has_ac:
        total += values.get("ac_cost", 0.0)
    return max(total, 0.0)


def weekly_report(
    week: dict[str, float],
    last_week: dict[str, float] | None,
    lang: str,
    currency: str,
    has_gas: bool,
    has_ac: bool,
    has_hot_water: bool = False,
    efficiency: float | None = None,
    last_efficiency: float | None = None,
    has_heaters: bool = False,
) -> str:
    """Text of the Sunday report. With the hot water split, gas lines are heating only."""
    lang = lang[:2].lower()
    lines: list[str] = []

    def heating_total(values: dict[str, float]) -> float:
        return _heating_total(values, has_gas, has_ac, has_hot_water, has_heaters)

    if has_gas:
        m3 = week.get("gas_m3", 0.0)
        cost = week.get("gas_cost", 0.0)
        hours = week.get("burner_h", 0.0)
        if has_hot_water:
            m3 -= week.get("dhw_m3", 0.0)
            cost -= week.get("dhw_cost", 0.0)
            hours -= week.get("dhw_h", 0.0)
        lines.append(
            notify_text(
                "report_gas_heating" if has_hot_water else "report_gas",
                lang,
                m3=_num(max(m3, 0.0), lang),
                cost=_num(max(cost, 0.0), lang, 2),
                hours=_num(max(hours, 0.0), lang),
                cur=currency,
            )
        )
    if efficiency is not None:
        if last_efficiency:
            change = (efficiency - last_efficiency) / last_efficiency * 100
            lines.append(notify_text("report_eff_last", lang, eff=_num(efficiency, lang, 2),
                                     last=_num(last_efficiency, lang, 2),
                                     change=("+" if change > 0 else "") + _num(change, lang, 0) + " %"))
        else:
            lines.append(notify_text("report_eff", lang, eff=_num(efficiency, lang, 2)))
    if has_ac:
        lines.append(
            notify_text(
                "report_ac",
                lang,
                kwh=_num(week.get("ac_kwh", 0.0), lang),
                cost=_num(week.get("ac_cost", 0.0), lang, 2),
                cur=currency,
            )
        )
    if has_heaters:
        lines.append(
            notify_text(
                "report_heaters",
                lang,
                kwh=_num(week.get("heater_kwh", 0.0), lang),
                cost=_num(week.get("heater_cost", 0.0), lang, 2),
                cur=currency,
            )
        )
    if not lines:
        return notify_text("report_empty", lang)
    lines.append(notify_text("report_total", lang, cost=_num(heating_total(week), lang, 2), cur=currency))
    if has_gas and has_hot_water:
        lines.append(
            notify_text(
                "report_hot_water",
                lang,
                m3=_num(week.get("dhw_m3", 0.0), lang),
                cost=_num(week.get("dhw_cost", 0.0), lang, 2),
                cur=currency,
            )
        )
    if last_week:
        lines.append(notify_text("report_last", lang, cost=_num(heating_total(last_week), lang, 2), cur=currency))
    return "\n".join(lines)


def monthly_report(
    month: dict[str, float],
    previous: dict[str, float] | None,
    lang: str,
    currency: str,
    has_gas: bool,
    has_ac: bool,
    has_hot_water: bool,
    month_key: str | None,
    previous_key: str | None,
    has_heaters: bool = False,
) -> str:
    """Text of the report on the first of the month about the month that ended.

    Gas against the ACs, the total cost, what the ACs saved against heating the
    same heat with gas, and the cost per degree-day against the month before
    (so a colder month is not mistaken for a worse one).
    """
    lang = lang[:2].lower()
    this_name = month_name(month_key, lang)
    prev_name = month_name(previous_key, lang)
    total = _heating_total(month, has_gas, has_ac, has_hot_water, has_heaters)
    used = month.get("gas_m3") or month.get("ac_kwh") or month.get("heater_kwh")
    if not (has_gas or has_ac or has_heaters) or total <= 0 and not used:
        return notify_text("month_empty", lang, month=this_name)
    # gas, hot water, AC, heater and total lines as in the weekly report
    text = weekly_report(month, None, lang, currency, has_gas, has_ac, has_hot_water, has_heaters=has_heaters)
    lines = text.split("\n")
    equivalent = month.get("ac_gas_cost", 0.0)
    if has_ac and has_gas and equivalent > 0 and month.get("ac_cost", 0.0) > 0:
        saved = equivalent - month.get("ac_cost", 0.0)
        lines.append(
            notify_text(
                "month_ac_saved" if saved >= 0 else "month_ac_lost",
                lang,
                cost=_num(abs(saved), lang, 2),
                gas=_num(equivalent, lang, 2),
                cur=currency,
            )
        )
    hdd = month.get("hdd", 0.0)
    if hdd >= 10 and total > 0:
        per = total / hdd
        prev_total = _heating_total(previous, has_gas, has_ac, has_hot_water, has_heaters) if previous else 0.0
        prev_hdd = previous.get("hdd", 0.0) if previous else 0.0
        if prev_hdd >= 10 and prev_total > 0:
            prev_per = prev_total / prev_hdd
            change = (per - prev_per) / prev_per * 100
            better = "month_same" if abs(change) < 5 else ("month_better" if change < 0 else "month_worse")
            lines.append(
                notify_text(
                    "month_per_hdd", lang, cost=_num(per, lang, 2), prev=_num(prev_per, lang, 2),
                    prev_month=prev_name, cur=currency,
                    change=("+" if change > 0 else "") + _num(change, lang, 0) + " %",
                    better=notify_text(better, lang),
                )
            )
        else:
            lines.append(notify_text("month_per_hdd_first", lang, cost=_num(per, lang, 2),
                                     hdd=_num(hdd, lang, 0), cur=currency))
    if previous:
        prev_total = _heating_total(previous, has_gas, has_ac, has_hot_water, has_heaters)
        if prev_total > 0:
            lines.append(notify_text("month_prev", lang, prev_month=prev_name,
                                     cost=_num(prev_total, lang, 2), cur=currency))
    return "\n".join(lines)
