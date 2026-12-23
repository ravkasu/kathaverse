"""Pick the next free publish slot for each format from config.yaml's schedule."""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def taken_slots(uploaded_dir: Path) -> set[str]:
    out = set()
    if uploaded_dir.exists():
        for f in uploaded_dir.glob("*/upload.json"):
            try:
                out.add(json.loads(f.read_text())["publish_at"])
            except (KeyError, json.JSONDecodeError):
                pass
    return out


def next_slot(cfg: dict, fmt: str, taken: set[str], now: datetime | None = None,
              min_lead: timedelta = timedelta(hours=1), days_ahead: int = 30,
              not_before: str | None = None) -> str:
    """ISO-8601 UTC time of the earliest free slot at least `min_lead` from now
    (and strictly after `not_before`, e.g. the episode a Short points to)."""
    tz = ZoneInfo(cfg["schedule"]["timezone"])
    times = cfg["schedule"]["short_publish_times" if fmt == "short" else "long_publish_times"]
    now = (now or datetime.now(timezone.utc)).astimezone(tz)
    if not_before:
        floor = datetime.strptime(not_before, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(tz)
        now = max(now, floor - min_lead + timedelta(seconds=1))
    for d in range(days_ahead):
        day = (now + timedelta(days=d)).date()
        for t in sorted(times):
            hh, mm = map(int, t.split(":"))
            slot = datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            iso = slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if slot - now >= min_lead and iso not in taken:
                return iso
    raise RuntimeError(f"No free {fmt} slot in the next {days_ahead} days")


def taken_counts(uploaded_dir: Path) -> Counter:
    """How many videos of each format are already scheduled at each publish time."""
    out: Counter = Counter()
    if uploaded_dir.exists():
        for f in uploaded_dir.glob("*/upload.json"):
            try:
                at = json.loads(f.read_text())["publish_at"]
                fmt = json.loads((f.parent / "metadata.json").read_text()).get("format", "short")
                out[(at, fmt)] += 1
            except (KeyError, OSError, json.JSONDecodeError):
                pass
    return out


def next_batch_slot(cfg: dict, fmt: str, counts: Counter, now: datetime | None = None,
                    min_lead: timedelta = timedelta(minutes=10), days_ahead: int = 60,
                    not_before: str | None = None) -> str:
    """Batch mode: everything for a day goes public together at schedule.batch_time,
    up to schedule.per_day[format] videos of each format. A Short may share its episode's time."""
    sch = cfg["schedule"]
    tz = ZoneInfo(sch["timezone"])
    key = "short" if fmt == "short" else "long"
    cap = int(sch["per_day"][key])
    # Optional schedule.batch_times: {short: ["12:00", "19:00"]} spreads a format over the day
    # (the day's cap split evenly over its times); otherwise everything goes at batch_time.
    times = sorted((sch.get("batch_times") or {}).get(key) or [sch["batch_time"]])
    per_time = -(-cap // len(times))
    now = (now or datetime.now(timezone.utc)).astimezone(tz)
    for d in range(days_ahead):
        day = (now + timedelta(days=d)).date()
        day_slots = []
        for t in times:
            hh, mm = map(int, t.split(":"))
            slot = datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            day_slots.append((slot, slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
        used = sum(counts[(iso, fmt)] for _, iso in day_slots)
        for slot, iso in day_slots:
            if slot - now < min_lead or (not_before and iso < not_before):
                continue
            if used < cap and counts[(iso, fmt)] < per_time:
                return iso
    raise RuntimeError(f"No free {fmt} batch slot in the next {days_ahead} days")
