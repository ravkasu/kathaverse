"""Turn raw YouTube and Trends signals into ranked, de-duplicated topic ideas."""
from __future__ import annotations

import json
import math
import re
import statistics
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

from .trends import BREAKOUT

YT_WEIGHT, TREND_WEIGHT = 0.6, 0.4
SIMILAR = 0.82


def normalise(text: str) -> str:
    text = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def similar(a: str, b: str) -> bool:
    a, b = normalise(a), normalise(b)
    if not a or not b:
        return False
    if a == b or SequenceMatcher(None, a, b).ratio() >= SIMILAR:
        return True
    # Same words in a different order ("helicopter booking for kedarnath" vs "kedarnath helicopter booking")
    stop = {"for", "to", "in", "of", "the", "a", "from", "near", "at"}
    ta, tb = set(a.split()) - stop, set(b.split()) - stop
    return bool(ta) and ta == tb


def pick_seeds(seeds: list[str], n: int, today: date | None = None) -> list[str]:
    """Rotate through seed keywords so each day searches a different slice (saves quota)."""
    if not seeds or n <= 0:
        return []
    n = min(n, len(seeds))
    start = ((today or date.today()).toordinal() * n) % len(seeds)
    return [seeds[(start + i) % len(seeds)] for i in range(n)]


def covered_topics(root: Path, scripts_dir: str, uploaded_dir: str) -> list[str]:
    """Topics already scripted or uploaded, so research doesn't suggest repeats."""
    topics = []
    for pattern in (f"{scripts_dir}/*.json", f"{uploaded_dir}/*/meta.json", f"{uploaded_dir}/*/script.json"):
        for f in root.glob(pattern):
            try:
                t = json.loads(f.read_text()).get("topic")
            except (json.JSONDecodeError, OSError):
                continue
            if t:
                topics.append(t)
    return topics


def _yt_signal(vpd: float, max_vpd: float) -> float:
    return math.log10(1 + vpd) / math.log10(1 + max_vpd) if max_vpd > 0 else 0.0


def _trend_signal(value: int) -> float:
    return math.log10(1 + value) / math.log10(1 + BREAKOUT)


def _format_hint(videos: list[dict]) -> str:
    shorts = [v["views_per_day"] for v in videos if v["is_short"]]
    longs = [v["views_per_day"] for v in videos if not v["is_short"]]
    if shorts and (not longs or statistics.median(shorts) >= statistics.median(longs)):
        return "short"
    return "long" if longs else "short"


def is_excluded(topic: str, exclude_terms) -> bool:
    words = f" {normalise(topic)} "
    return any(f" {normalise(t)} " in words for t in exclude_terms)


def build_ideas(videos: list[dict], trend_rows: list[dict], covered: list[str] = (), limit: int = 30,
                exclude_terms=()) -> list[dict]:
    ideas: list[dict] = []
    trend_rows = [r for r in trend_rows if not is_excluded(r["query"], exclude_terms)]

    # 1. One idea per YouTube query: demand = median views/day of its top 5 videos.
    by_query: dict[str, list[dict]] = {}
    for v in videos:
        by_query.setdefault(v["query"], []).append(v)
    medians = {q: statistics.median(sorted((x["views_per_day"] for x in vs), reverse=True)[:5])
               for q, vs in by_query.items()}
    max_vpd = max(medians.values(), default=0)
    for q, vs in by_query.items():
        top = sorted(vs, key=lambda x: x["views_per_day"], reverse=True)
        ideas.append({
            "topic": q, "seed": q, "sources": ["youtube"],
            "yt_signal": _yt_signal(medians[q], max_vpd), "trend_signal": 0.0,
            "median_views_per_day": round(medians[q], 1),
            "suggested_format": _format_hint(vs),
            "examples": [{"title": x["title"], "channel": x["channel"], "views": x["views"],
                          "views_per_day": x["views_per_day"], "is_short": x["is_short"],
                          "url": f"https://youtu.be/{x['id']}"} for x in top[:3]],
        })

    # 2. Rising Trends queries: merge into a matching idea or add a new one.
    for row in sorted(trend_rows, key=lambda r: r["value"], reverse=True):
        sig = _trend_signal(row["value"])
        match = next((i for i in ideas if similar(i["topic"], row["query"])
                      or any(similar(q, row["query"]) for q in i.get("rising_queries", []))), None)
        if match:
            match["trend_signal"] = max(match["trend_signal"], sig)
            if "trends" not in match["sources"]:
                match["sources"].append("trends")
            match.setdefault("rising_queries", []).append(row["query"])
            continue
        parent = next((i for i in ideas if i["seed"] == row["seed"]), None)
        ideas.append({
            "topic": row["query"], "seed": row["seed"], "sources": ["trends"],
            "yt_signal": parent["yt_signal"] * 0.5 if parent else 0.0,  # inherits half the seed's demand
            "trend_signal": sig, "trend_rise_pct": row["value"],
            "suggested_format": parent["suggested_format"] if parent else "short",
            "examples": [],
        })

    # 3. Drop already-covered topics, score, rank.
    fresh = [i for i in ideas if not any(similar(i["topic"], c) for c in covered)]
    for i in fresh:
        i["score"] = round(100 * (YT_WEIGHT * i["yt_signal"] + TREND_WEIGHT * i["trend_signal"]), 1)
        i["yt_signal"] = round(i["yt_signal"], 3)
        i["trend_signal"] = round(i["trend_signal"], 3)
    fresh.sort(key=lambda i: i["score"], reverse=True)
    for rank, i in enumerate(fresh[:limit], 1):
        i["rank"] = rank
    return fresh[:limit]
