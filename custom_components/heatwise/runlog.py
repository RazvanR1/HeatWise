"""Log of every run of the boiler and of each air conditioner, with its use and cost.

Pure logic: the controller feeds it the slices it already books for the gas and
AC energy counters, and this module joins slices that belong to the same run.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

RUN_MERGE_SECONDS = 600  # a boiler that pauses for less than this is still one run
RUN_LOG_MAX = 500
SEGMENT_JOIN_SECONDS = 20  # slices this close are the same burn
SEGMENTS_MAX = 60
DEVICE_BOILER = "boiler"
AC_PREFIX = "ac:"

KIND_HEATING = "heating"
KIND_HOT_WATER = "hot_water"
KIND_MIXED = "mixed"


def _parse(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


def add_slice(
    runs: list[dict[str, Any]],
    device: str,
    start: datetime,
    end: datetime,
    amount: float,
    cost: float | None,
    *,
    hot_water: float = 0.0,
    reason: str | None = None,
    zones: list[str] | None = None,
) -> None:
    """Add a piece of running time to the run it belongs to, or start a new run."""
    seconds = (end - start).total_seconds()
    if seconds <= 0:
        return
    last = next((r for r in reversed(runs[-30:]) if r["device"] == device), None)
    last_end = _parse(last["end"]) if last else None
    if last is not None and last_end is not None and start <= last_end + timedelta(seconds=RUN_MERGE_SECONDS):
        last["end"] = max(last_end, end).isoformat()
        last["on_s"] = round(last["on_s"] + seconds, 1)
        last["amount"] = round(last["amount"] + amount, 4)
        last["hot_water"] = round(last.get("hot_water", 0.0) + hot_water, 4)
        if cost is not None:
            last["cost"] = round((last.get("cost") or 0.0) + cost, 4)
        segments = last.setdefault("segments", [[last["start"], last_end.isoformat()]])
        seg_end = _parse(segments[-1][1])
        if seg_end is not None and start <= seg_end + timedelta(seconds=SEGMENT_JOIN_SECONDS):
            segments[-1][1] = max(seg_end, end).isoformat()
        else:
            segments.append([start.isoformat(), end.isoformat()])
            del segments[:-SEGMENTS_MAX]
        last["cycles"] = len(segments)
        for name in zones or []:
            if name not in last["zones"]:
                last["zones"].append(name)
        return
    runs.append(
        {
            "device": device,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "on_s": round(seconds, 1),
            "amount": round(amount, 4),
            "hot_water": round(hot_water, 4),
            "cost": round(cost, 4) if cost is not None else None,
            "reason": reason,
            "zones": list(zones or []),
            "cycles": 1,
            "segments": [[start.isoformat(), end.isoformat()]],
        }
    )
    del runs[:-RUN_LOG_MAX]


def run_kind(run: dict[str, Any]) -> str:
    """Heating, hot water or both, from the hot water share of the gas."""
    if not run["device"] == DEVICE_BOILER:
        return KIND_HEATING
    amount = run.get("amount") or 0.0
    share = (run.get("hot_water") or 0.0) / amount if amount > 0 else 0.0
    if share >= 0.8:
        return KIND_HOT_WATER
    if share <= 0.2:
        return KIND_HEATING
    return KIND_MIXED
