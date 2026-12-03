from datetime import datetime, timedelta, UTC

from custom_components.heatwise.runlog import KIND_HOT_WATER, KIND_MIXED, add_slice, run_kind

T0 = datetime(2026, 12, 3, 6, 0, tzinfo=UTC)


def test_slices_join_into_one_run_and_new_runs_start_after_a_pause():
    runs: list = []
    add_slice(runs, "boiler", T0, T0 + timedelta(minutes=5), 0.08, 0.25, reason="schedule_comfort", zones=["Kitchen"])
    add_slice(runs, "boiler", T0 + timedelta(minutes=5), T0 + timedelta(minutes=9), 0.06, 0.2)
    add_slice(runs, "boiler", T0 + timedelta(minutes=15), T0 + timedelta(minutes=20), 0.08, 0.25)
    assert len(runs) == 1
    r = runs[0]
    assert [s[1][11:16] for s in r["segments"]] == ["06:09", "06:20"] and r["segments"][1][0][11:16] == "06:15"
    assert r["on_s"] == 14 * 60 and r["cycles"] == 2 and abs(r["cost"] - 0.7) < 1e-9 and r["zones"] == ["Kitchen"]
    add_slice(runs, "boiler", T0 + timedelta(hours=2), T0 + timedelta(hours=2, minutes=3), 0.05, 0.15, hot_water=0.05)
    add_slice(runs, "ac:l1", T0, T0 + timedelta(minutes=30), 0.4, 0.46, zones=["Living"])
    assert len(runs) == 3 and run_kind(runs[1]) == KIND_HOT_WATER
    runs[0]["hot_water"] = 0.1
    assert run_kind(runs[0]) == KIND_MIXED


def test_log_is_capped():
    runs: list = []
    for i in range(520):
        start = T0 + timedelta(hours=i)
        add_slice(runs, "boiler", start, start + timedelta(minutes=1), 0.01, None)
    assert len(runs) == 500 and runs[-1]["cost"] is None
