"""Per-room thermal model: how fast a room warms up and cools down.

A room is treated as one heat store that loses heat to the outside:

    dT/dt = g - k (T - T_out)      while heating
    dT/dt =   - k (T - T_out)      while nothing heats

``k`` (per hour) is learned from cool-downs, ``g`` (°C per hour, the heating's own
strength) from warm-ups with ``k`` known, and ``lag`` (minutes) is the dead time
between the heating starting and the room starting to warm (water, radiators and
air have to heat up first). With ``g`` and ``k`` the warm-up time follows the
outdoor temperature by itself: on a cold day the room loses more on the way up.

Kept free of Home Assistant so it is easy to test.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .const import (
    COOL_K_MAX,
    COOL_K_MIN,
    HEAT_RATE_MAX,
    HEAT_RATE_MIN,
    LAG_MAX_MINUTES,
    PREHEAT_FACTOR_MAX,
    PREHEAT_FACTOR_MIN,
)

GAIN_MAX = 15.0  # °C/h: anything above is a measuring error


@dataclass
class RoomModel:
    """What HeatWise learned about one room (or the whole house)."""

    gain: float | None = None  # g, °C/h
    lag: float | None = None  # minutes
    factor: float = 1.0  # learned correction of the preheat lead (late: >1, early: <1)
    warmups: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {"gain": self.gain, "lag": self.lag, "factor": self.factor, "warmups": self.warmups}

    @classmethod
    def from_dict(cls, data: Any) -> RoomModel:
        if not isinstance(data, dict):
            return cls()

        def num(key: str) -> float | None:
            try:
                value = data.get(key)
                return None if value is None else float(value)
            except (TypeError, ValueError):
                return None

        factor = num("factor") or 1.0
        return cls(
            gain=num("gain"),
            lag=num("lag"),
            factor=min(max(factor, PREHEAT_FACTOR_MIN), PREHEAT_FACTOR_MAX),
            warmups=int(num("warmups") or 0),
        )


def _smooth(previous: float | None, value: float, weight: float = 0.3) -> float:
    return value if previous is None else (1 - weight) * previous + weight * value


def learn_gain(
    previous: float | None, start: float, end: float, outdoor: float, hours: float, k: float
) -> float | None:
    """Heating strength g (°C/h) from one warm-up, smoothed with the previous one.

    Solves end = T_eq + (start - T_eq) e^(-k t), T_eq = outdoor + g / k, for g.
    """
    if hours < 0.25 or end - start < 0.5 or not COOL_K_MIN <= k <= COOL_K_MAX:
        return None
    decay = math.exp(-k * hours)
    g = k * ((end - outdoor) - (start - outdoor) * decay) / (1 - decay)
    if not HEAT_RATE_MIN <= g <= GAIN_MAX:
        return None
    return round(_smooth(previous, g), 3)


def learn_lag(previous: float | None, minutes: float) -> float | None:
    """Dead time (minutes) of one warm-up, smoothed with the previous one."""
    if minutes < 0 or minutes > LAG_MAX_MINUTES:
        return None
    return round(_smooth(previous, minutes), 1)


def warmup_minutes(
    room: float, target: float, outdoor: float | None, k: float | None, model: RoomModel | None
) -> float | None:
    """Minutes the heating needs to bring ``room`` to ``target``, None when unknown.

    ``inf`` when the room cannot reach the target at this outdoor temperature.
    The learned correction factor and dead time are included.
    """
    if target <= room:
        return 0.0
    if model is None or model.gain is None or not k or outdoor is None:
        return None
    lag = model.lag or 0.0
    equilibrium = outdoor + model.gain / k
    if equilibrium <= target + 0.05:
        return math.inf
    hours = -math.log((equilibrium - target) / (equilibrium - room)) / k
    return (lag + hours * 60) * model.factor


def linear_minutes(room: float, target: float, rate: float, factor: float = 1.0) -> float:
    """Minutes to warm up at a plain rate (°C/h), before the model has been learned."""
    if target <= room:
        return 0.0
    rate = min(max(rate, HEAT_RATE_MIN), HEAT_RATE_MAX)
    return (target - room) / rate * 60 * factor


def adjust_factor(factor: float, shortfall: float, early_minutes: float | None) -> float:
    """Correct the preheat lead after a warm-up before the schedule.

    ``shortfall`` is how far below comfort the room still was when comfort
    started; ``early_minutes`` how long before the start it reached comfort
    (None if it did not).
    """
    if shortfall > 0.3:
        factor *= 1 + min(shortfall, 2.0) * 0.15
    elif early_minutes is not None and early_minutes > 20:
        factor *= max(0.85, 1 - early_minutes / 600)
    return round(min(max(factor, PREHEAT_FACTOR_MIN), PREHEAT_FACTOR_MAX), 3)


def mean_outdoor(values: list[float], fallback: float | None) -> float | None:
    """Mean of forecast temperatures, or ``fallback`` when there are none."""
    return round(sum(values) / len(values), 1) if values else fallback



@dataclass
class HeatSession:
    """One warm-up being measured."""

    started: Any  # datetime
    start_temp: float
    target: float
    out_sum: float = 0.0
    out_n: int = 0
    moved_at: Any = None  # datetime when the room had gained LAG_RISE
    moved_temp: float | None = None

    def add_outdoor(self, outdoor: float | None) -> None:
        if outdoor is not None:
            self.out_sum += outdoor
            self.out_n += 1

    @property
    def outdoor(self) -> float | None:
        return self.out_sum / self.out_n if self.out_n else None

    def as_dict(self) -> dict[str, Any]:
        return {
            "started": self.started.isoformat(),
            "start_temp": self.start_temp,
            "target": self.target,
            "outdoor": round(self.outdoor, 1) if self.outdoor is not None else None,
            "moved_at": self.moved_at.isoformat() if self.moved_at else None,
        }
