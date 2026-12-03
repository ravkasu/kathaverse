"""Research run: python -m pipeline.research [--queries "a" "b"] [--no-youtube] [--no-trends]

Writes ranked ideas to queue/ideas.json. YouTube search needs YOUTUBE_API_KEY in .env.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv

from pipeline.config import ROOT, load_config
from pipeline.quota import QuotaExceeded, QuotaLedger

from . import rank, trends, youtube


def run(cfg, root=ROOT, queries=None, use_youtube=True, use_trends=True,
        search_fn=youtube.search_videos, trends_fn=trends.rising_queries, clock=None) -> dict:
    r = cfg["research"]
    warnings: list[str] = []
    seeds = queries or rank.pick_seeds(r["seed_keywords"], r["youtube_search_per_run"])
    ledger = QuotaLedger.from_config(cfg, root, clock=clock)

    videos = []
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if use_youtube and not api_key:
        warnings.append("YOUTUBE_API_KEY not set in .env: skipped YouTube search")
    elif use_youtube:
        for q in seeds:
            try:
                videos += search_fn(q, api_key, ledger, region=cfg["channel"]["audience_country"])
            except QuotaExceeded as exc:
                warnings.append(f"Quota: {exc}")
                break
            except Exception as exc:
                warnings.append(f"YouTube search failed for '{q}': {exc}")

    trend_rows = []
    if use_trends:
        trend_rows, tw = trends_fn(seeds, geo=r["trends_geo"], timeframe=r["trends_timeframe"])
        warnings += tw

    covered = rank.covered_topics(root, cfg["paths"]["scripts_dir"], cfg["review"]["uploaded_dir"])
    ideas = rank.build_ideas(videos, trend_rows, covered, limit=r["max_ideas"],
                             exclude_terms=r.get("exclude_terms", []))

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "niche": cfg["channel"]["niche"],
        "searched": seeds,
        "quota_used_today": ledger.used_today(),
        "quota_remaining_today": ledger.remaining(),
        "warnings": warnings,
        "ideas": ideas,
    }
    path = root / cfg["paths"]["ideas_file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False))
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--queries", nargs="+", help="search these instead of rotating seed keywords")
    p.add_argument("--no-youtube", action="store_true")
    p.add_argument("--no-trends", action="store_true")
    a = p.parse_args(argv)

    load_dotenv(ROOT / ".env")
    cfg = load_config()
    out = run(cfg, queries=a.queries, use_youtube=not a.no_youtube, use_trends=not a.no_trends)

    print(f"Searched: {', '.join(out['searched'])}")
    for w in out["warnings"]:
        print(f"WARNING: {w}")
    print(f"\n{'#':>2}  {'score':>5}  {'fmt':5}  {'sources':14}  topic")
    for i in out["ideas"][:15]:
        print(f"{i['rank']:>2}  {i['score']:>5}  {i['suggested_format']:5}  {'+'.join(i['sources']):14}  {i['topic']}")
    print(f"\n{len(out['ideas'])} ideas -> {cfg['paths']['ideas_file']}")
    print(f"Quota today: {out['quota_used_today']} used, {out['quota_remaining_today']} left")
    return 0 if out["ideas"] else 2


if __name__ == "__main__":
    sys.exit(main())
