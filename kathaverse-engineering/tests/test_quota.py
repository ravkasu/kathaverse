from datetime import datetime

import pytest

from pipeline.quota import RESET_TZ, QuotaExceeded, QuotaLedger

COSTS = {"videos.insert": 1600, "search.list": 100, "videos.list": 1}


class Clock:
    def __init__(self, dt):
        self.dt = dt

    def __call__(self):
        return self.dt


def make(tmp_path, clock, limit=2000, margin=100):
    return QuotaLedger(tmp_path / "q.json", limit, COSTS, margin, clock)


def test_spend_and_remaining(tmp_path):
    led = make(tmp_path, Clock(datetime(2026, 11, 24, 9, tzinfo=RESET_TZ)))
    led.spend("search.list")
    led.spend("videos.list", 2)
    assert led.used_today() == 102
    assert led.remaining() == 1900 - 102


def test_refuses_over_budget_without_recording(tmp_path):
    led = make(tmp_path, Clock(datetime(2026, 11, 24, 9, tzinfo=RESET_TZ)))
    led.spend("videos.insert")
    assert not led.can_spend("videos.insert")
    with pytest.raises(QuotaExceeded):
        led.spend("videos.insert")
    assert led.used_today() == 1600


def test_resets_at_pacific_midnight(tmp_path):
    clock = Clock(datetime(2026, 11, 24, 23, 59, tzinfo=RESET_TZ))
    led = make(tmp_path, clock)
    led.spend("videos.insert")
    clock.dt = datetime(2026, 11, 25, 0, 1, tzinfo=RESET_TZ)
    assert led.used_today() == 0


def test_unknown_operation(tmp_path):
    led = make(tmp_path, Clock(datetime(2026, 11, 24, tzinfo=RESET_TZ)))
    with pytest.raises(KeyError, match="quota.costs"):
        led.spend("captions.insert")


def test_persists_between_instances(tmp_path):
    clock = Clock(datetime(2026, 11, 24, 9, tzinfo=RESET_TZ))
    make(tmp_path, clock).spend("search.list")
    assert make(tmp_path, clock).used_today() == 100
