"""Build the stats report: subscribers, views, YPP progress, best videos."""
from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path

# YouTube Partner Program (full ad revenue) thresholds.
YPP = {"subscribers": 1000, "shorts_views_90d": 10_000_000, "watch_hours_365d": 4000}
# Lower tier (fan funding, Shopping), for reference.
YPP_LOWER = {"subscribers": 500, "shorts_views_90d": 3_000_000, "watch_hours_365d": 3000}


def uploaded_videos(uploaded_dir: Path) -> list[dict]:
    out = []
    if not uploaded_dir.exists():
        return out
    for rec in sorted(uploaded_dir.glob("*/upload.json")):
        up = json.loads(rec.read_text())
        meta = json.loads((rec.parent / "metadata.json").read_text())
        out.append({"id": rec.parent.name, "video_id": up["video_id"], "format": meta["format"],
                    "title": meta["title"], "publish_at": up.get("publish_at")})
    return out


def video_stats(youtube, ids: list[str], ledger=None) -> dict[str, dict]:
    """views/likes/comments per video id (1 unit per 50 ids)."""
    out = {}
    for i in range(0, len(ids), 50):
        if ledger is not None:
            ledger.spend("videos.list")
        resp = youtube.videos().list(part="statistics,status", id=",".join(ids[i:i + 50])).execute()
        for it in resp.get("items", []):
            s = it.get("statistics", {})
            out[it["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                             "comments": int(s.get("commentCount", 0)),
                             "privacy": it.get("status", {}).get("privacyStatus")}
    return out


def channel_stats(youtube, ledger=None) -> dict:
    if ledger is not None:
        ledger.spend("channels.list")
    it = youtube.channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"]
    return {"subscribers": int(it.get("subscriberCount", 0)), "views": int(it.get("viewCount", 0)),
            "videos": int(it.get("videoCount", 0))}


def analytics_totals(yta, today: date) -> dict | None:
    """Shorts views (90 days) and long-video watch hours (365 days) from the Analytics API.
    None if the Analytics API isn't available (e.g. not enabled in Google Cloud)."""
    try:
        def q(days):
            return yta.reports().query(ids="channel==MINE", startDate=(today - timedelta(days=days)).isoformat(),
                                       endDate=today.isoformat(), metrics="views,estimatedMinutesWatched",
                                       dimensions="creatorContentType").execute()
        shorts_views = sum(int(r[1]) for r in q(90).get("rows", []) or [] if r[0] == "SHORTS")
        minutes = sum(float(r[2]) for r in q(365).get("rows", []) or [] if r[0] != "SHORTS")
        return {"shorts_views_90d": shorts_views, "watch_hours_365d": round(minutes / 60, 1)}
    except Exception as exc:  # report still works from the Data API numbers
        return {"error": str(exc)[:200]}


def progress(value: float, target: float) -> str:
    pct = min(100.0, 100.0 * value / target) if target else 0.0
    filled = int(pct // 5)
    return f"{'█' * filled}{'░' * (20 - filled)} {pct:.1f}%"


def build(channel_name: str, ch: dict, videos: list[dict], stats: dict, an: dict | None, today: date) -> dict:
    rows = []
    for v in videos:
        s = stats.get(v["video_id"], {})
        rows.append({**v, **s})
    shorts = [r for r in rows if r["format"] == "short"]
    longs = [r for r in rows if r["format"] == "long"]
    # Fallback estimate when Analytics isn't available: all our Shorts are under 90 days old.
    shorts_views = (an or {}).get("shorts_views_90d")
    if shorts_views is None:
        shorts_views = sum(r.get("views", 0) for r in shorts)
    hours = (an or {}).get("watch_hours_365d")
    return {"date": today.isoformat(), "channel": channel_name, **ch,
            "shorts_views_90d": shorts_views, "watch_hours_365d": hours,
            "analytics_error": (an or {}).get("error"),
            "top": sorted(rows, key=lambda r: -r.get("views", 0))[:10],
            "n_shorts": len(shorts), "n_long": len(longs)}


def markdown(r: dict) -> str:
    hours = r["watch_hours_365d"]
    lines = [f"# {r['channel']}: stats {r['date']}", "",
             f"Subscribers **{r['subscribers']:,}** · total views **{r['views']:,}** · videos {r['videos']}", "",
             "## Monetization (YouTube Partner Program)", "",
             "| Goal | Now | Target | Progress |", "|---|---|---|---|",
             f"| Subscribers | {r['subscribers']:,} | {YPP['subscribers']:,} | {progress(r['subscribers'], YPP['subscribers'])} |",
             f"| Shorts views, last 90 days | {r['shorts_views_90d']:,} | {YPP['shorts_views_90d']:,} | "
             f"{progress(r['shorts_views_90d'], YPP['shorts_views_90d'])} |"]
    if hours is not None:
        lines.append(f"| Watch hours, last 12 months (or) | {hours:,} | {YPP['watch_hours_365d']:,} | "
                     f"{progress(hours, YPP['watch_hours_365d'])} |")
    if r.get("analytics_error"):
        lines += ["", f"_Analytics API unavailable, Shorts views estimated from public counts: {r['analytics_error'][:120]}_"]
    lines += ["", "## Top videos", "", "| Video | Type | Views | Likes | Comments |", "|---|---|---|---|---|"]
    for v in r["top"]:
        lines.append(f"| {v['title'][:60]} | {v['format']} | {v.get('views', 0):,} | {v.get('likes', 0)} | "
                     f"{v.get('comments', 0)} |")
    return "\n".join(lines) + "\n"


def write(r: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    md = out_dir / f"{r['date']}.md"
    md.write_text(markdown(r))
    hist = out_dir / "history.csv"
    new = not hist.exists()
    with open(hist, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["date", "subscribers", "views", "videos", "shorts_views_90d", "watch_hours_365d"])
        w.writerow([r["date"], r["subscribers"], r["views"], r["videos"], r["shorts_views_90d"], r["watch_hours_365d"]])
    return md
