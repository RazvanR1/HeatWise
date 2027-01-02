"""Device care: valve calibration, commands that did not arrive, valve exercise, batteries.

Kept free of Home Assistant state handling so it is easy to test.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from .const import (
    BATTERY_LOW,
    BATTERY_OK,
    EXERCISE_HOUR,
    EXERCISE_MINUTES,
    EXERCISE_WEEKDAY,
    TRV_OFFSET_MAX,
    TRV_OFFSET_SMOOTHING,
)


def trv_offset(previous: float | None, valve_reading: float | None, room: float | None) -> float | None:
    """How much warmer the valve measures than the room, smoothed over several minutes.

    A valve sits on the radiator and reads warmer than the room; it closes too early.
    Raising its setpoint by this offset makes the room, not the valve, reach the target.
    """
    if valve_reading is None or room is None:
        return previous
    raw = min(max(valve_reading - room, -TRV_OFFSET_MAX), TRV_OFFSET_MAX)
    if previous is None:
        return round(raw, 2)
    return round(previous + TRV_OFFSET_SMOOTHING * (raw - previous), 2)


@dataclass
class Delivery:
    """A setpoint sent to a device that has not shown it yet."""

    value: float
    first: datetime
    attempts: int = 1
    notified: bool = False


def track_delivery(
    pending: Delivery | None, value: float, shown: float | None, step: float, now: datetime
) -> Delivery | None:
    """Follow one setpoint until the device shows it; a new value starts over."""
    if shown is not None and abs(shown - value) < step / 2:
        return None
    if pending is None or abs(pending.value - value) >= 0.01:
        return Delivery(value, now)
    pending.attempts += 1
    return pending


@dataclass(frozen=True)
class SentCommand:
    """A command HeatWise sent to a thermostat, to tell its echo from a person's change."""

    value: float
    when: datetime
    before: float | None = None  # what the thermostat showed when it was sent
    step: float = 0.0
    switches: bool = False  # a mode or preset change: the device may show a stored setpoint first

    def shows(self, value: float) -> bool:
        return abs(self.value - value) < max(self.step / 2, 0.01)


def is_own_echo(
    sent: list[SentCommand], value: float, by_person: bool, grace: timedelta, now: datetime
) -> bool:
    """Is this setpoint the thermostat answering our commands, and not somebody's choice?

    The last command may be answered late (a sleeping valve), so it counts at any age:
    the caller forgets it once a person or a newer target replaces it. Older commands,
    the value from before (a late poll) and the side effects of a mode change only count
    for a short while, and never when Home Assistant knows a person made the change.
    """
    if not sent:
        return False
    if sent[-1].shows(value):
        return True
    if by_person:
        return False
    return any(
        cmd.switches or cmd.shows(value) or (cmd.before is not None and abs(cmd.before - value) < 0.01)
        for cmd in sent
        if now - cmd.when < grace
    )


def delivery_failed(pending: Delivery | None, min_attempts: int, min_minutes: float, now: datetime) -> bool:
    """True once, when a setpoint keeps not arriving."""
    if pending is None or pending.notified:
        return False
    return pending.attempts >= min_attempts and now - pending.first >= timedelta(minutes=min_minutes)


def exercise_due(local_now: datetime, last_done: str | None) -> bool:
    """The weekly valve exercise starts now (once on that day)."""
    return (
        local_now.weekday() == EXERCISE_WEEKDAY
        and local_now.hour == EXERCISE_HOUR
        and local_now.minute < EXERCISE_MINUTES
        and last_done != local_now.date().isoformat()
    )


def battery_low(level: str | None, was_low: bool) -> bool | None:
    """Low battery from a battery sensor (%) or a battery binary sensor (on = low).

    None when the state says nothing (unavailable). Between the two limits the
    previous answer is kept, so a level around 20 % does not send a message a day.
    """
    if level in (None, "unknown", "unavailable", ""):
        return None
    if level in ("on", "off"):
        return level == "on"
    try:
        value = float(level)
    except ValueError:
        return None
    if value < BATTERY_LOW:
        return True
    if value >= BATTERY_OK:
        return False
    return was_low
