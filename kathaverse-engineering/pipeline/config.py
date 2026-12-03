"""Load and validate config.yaml, and estimate daily YouTube API quota use.

Run `python -m pipeline.config` to check the config and print the quota plan.
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config.yaml"
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class ConfigError(ValueError):
    """Raised when config.yaml is missing something or breaks a pipeline rule."""


@dataclass
class QuotaPlan:
    uploads: int
    thumbnails: int
    searches: int
    units: int
    budget: int
    warnings: list[str] = field(default_factory=list)

    @property
    def fits(self) -> bool:
        return self.units <= self.budget


def load_config(path: str | os.PathLike | None = None) -> dict:
    path = Path(path) if path else DEFAULT_CONFIG
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}")
    with open(path, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}
    validate(cfg)
    return cfg


def _require(cfg: dict, dotted: str):
    node = cfg
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            raise ConfigError(f"Missing config key: {dotted}")
        node = node[part]
    return node


def validate(cfg: dict) -> None:
    for key in (
        "channel.niche",
        "channel.value_promise",
        "formats",
        "schedule.timezone",
        "schedule.shorts_per_day",
        "schedule.long_per_day",
        "review.required",
        "quota.daily_limit",
        "quota.costs",
    ):
        _require(cfg, key)

    # Human review gate is a hard rule, not a preference.
    if cfg["review"]["required"] is not True:
        raise ConfigError("review.required must be true: every video needs a human review before upload")

    sched = cfg["schedule"]
    for kind, count_key, times_key in (
        ("short", "shorts_per_day", "short_publish_times"),
        ("long", "long_per_day", "long_publish_times"),
    ):
        count = sched[count_key]
        if not isinstance(count, int) or count < 0:
            raise ConfigError(f"schedule.{count_key} must be a whole number >= 0")
        times = sched.get(times_key, [])
        if count and len(times) != count:
            raise ConfigError(f"schedule.{times_key} needs exactly {count} times, found {len(times)}")
        for t in times:
            if not _TIME.match(str(t)):
                raise ConfigError(f"schedule.{times_key}: '{t}' is not HH:MM (24h)")
        if count and not cfg["formats"].get(kind, {}).get("enabled"):
            raise ConfigError(f"schedule asks for {kind} videos but formats.{kind}.enabled is false")

    for kind, fmt in cfg["formats"].items():
        if fmt.get("min_duration", 0) > fmt.get("max_duration", 0):
            raise ConfigError(f"formats.{kind}: min_duration is longer than max_duration")
    short = cfg["formats"].get("short")
    if short and short.get("max_duration", 0) > 180:
        raise ConfigError("formats.short.max_duration cannot exceed 180 s (YouTube Shorts limit)")


def estimate_daily_quota(cfg: dict) -> QuotaPlan:
    """Worst-case daily units: every upload, one thumbnail per long video, research searches.

    Custom thumbnails cannot be set on Shorts through the API, so only long videos count.
    Reads (videos.list, channels.list) cost 1 unit and are covered by the safety margin.
    """
    costs = cfg["quota"]["costs"]
    sched = cfg["schedule"]
    uploads = sched["shorts_per_day"] + sched["long_per_day"]
    thumbnails = sched["long_per_day"]
    searches = cfg.get("research", {}).get("youtube_search_per_run", 0)
    units = (
        uploads * costs["videos.insert"]
        + thumbnails * costs["thumbnails.set"]
        + searches * costs["search.list"]
    )
    budget = cfg["quota"]["daily_limit"] - cfg["quota"].get("safety_margin", 0)
    plan = QuotaPlan(uploads, thumbnails, searches, units, budget)

    if not plan.fits:
        plan.warnings.append(
            f"Planned {units} units/day is over the {budget}-unit budget "
            f"({cfg['quota']['daily_limit']} limit minus margin). Uploads past the budget "
            "will be held for the next day, or request a quota increase from Google."
        )
    elif units > 0.85 * budget:
        plan.warnings.append(
            f"Planned {units} units/day uses {units * 100 // budget}% of the budget: one retry "
            "or extra search could push you over."
        )
    return plan


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    try:
        cfg = load_config(argv[0] if argv else None)
    except ConfigError as exc:
        print(f"CONFIG ERROR: {exc}")
        return 1
    plan = estimate_daily_quota(cfg)
    print(f"Config OK: {cfg['channel']['name']} ({cfg['channel']['niche']})")
    print(
        f"Daily plan: {cfg['schedule']['shorts_per_day']} Shorts + "
        f"{cfg['schedule']['long_per_day']} long videos"
    )
    print(
        f"Quota: {plan.uploads} uploads, {plan.thumbnails} thumbnails, {plan.searches} searches "
        f"= {plan.units} units of {plan.budget} budget"
    )
    for w in plan.warnings:
        print(f"WARNING: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
