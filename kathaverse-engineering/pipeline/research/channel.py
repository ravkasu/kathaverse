"""Learn from the channel's own public videos: python -m pipeline.research.channel

Uses only the API key (public data): channels.list + playlistItems.list + videos.list,
about 3 quota units per 50 videos. Private analytics (watch time, retention, countries)
need OAuth and come in Phase 9.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

from pipeline.config import ROOT, load_config
from pipeline.quota import QuotaLedger

from .youtube import _get, parse_duration

STOP = set("""a an and the of in on at to for with is are be this that your you my our from by
or as it its how what why who when where all into than more most very just top best 4k hd shorts
short video videos ki ke ka hai""".split())


def fetch_channel_videos(handle, api_key, ledger, max_videos=50, session=None, now=None):
    session = session or requests.Session()
    now = now or datetime.now(timezone.utc)
    ledger.spend("channels.list")
    ch = _get(session, "channels", {"part": "snippet,statistics,contentDetails",
                                     "forHandle": handle.lstrip("@"), "key": api_key})
    if not ch.get("items"):
        raise RuntimeError(f"Channel {handle} not found")
    c = ch["items"][0]
    uploads = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while len(ids) < max_videos:
        ledger.spend("playlistItems.list")
        page = _get(session, "playlistItems", {"part": "contentDetails", "playlistId": uploads,
                                                "maxResults": 50, "pageToken": token or "", "key": api_key})
        ids += [it["contentDetails"]["videoId"] for it in page.get("items", [])]
        token = page.get("nextPageToken")
        if not token:
            break
    ids = ids[:max_videos]
    videos = []
    for i in range(0, len(ids), 50):
        ledger.spend("videos.list")
        data = _get(session, "videos", {"part": "snippet,statistics,contentDetails",
                                         "id": ",".join(ids[i:i + 50]), "key": api_key})
        for it in data.get("items", []):
            sn, st = it["snippet"], it.get("statistics", {})
            pub = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            age = max((now - pub).total_seconds() / 86400, 0.5)
            dur = parse_duration(it["contentDetails"].get("duration", ""))
            views = int(st.get("viewCount", 0))
            videos.append({
                "id": it["id"], "title": sn["title"], "published_at": sn["publishedAt"],
                "age_days": round(age, 1), "duration_s": dur, "is_short": 0 < dur <= 180,
                "views": views, "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0)),
                "views_per_day": round(views / age, 1),
                "tags": sn.get("tags", []),
                "hashtags": re.findall(r"#\w+", sn.get("description", "") + " " + sn["title"]),
                "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
            })
    info = {"title": c["snippet"]["title"], "country": c["snippet"].get("country"),
            "subscribers": int(c["statistics"].get("subscriberCount", 0)),
            "total_views": int(c["statistics"].get("viewCount", 0)),
            "video_count": int(c["statistics"].get("videoCount", 0))}
    return info, videos


def _words(title):
    return [w for w in re.findall(r"[a-z]+", title.lower()) if w not in STOP and len(w) > 2]


def summarise(videos: list[dict]) -> dict:
    if not videos:
        return {}
    ranked = sorted(videos, key=lambda v: v["views"], reverse=True)
    half = max(1, len(ranked) // 2)
    top, bottom = ranked[:half], ranked[half:]
    tw, bw = Counter(w for v in top for w in set(_words(v["title"]))), Counter(w for v in bottom for w in set(_words(v["title"])))
    shorts, longs = [v for v in videos if v["is_short"]], [v for v in videos if not v["is_short"]]
    med = lambda xs: round(statistics.median(xs), 1) if xs else None
    return {
        "videos_analysed": len(videos),
        "median_views_short": med([v["views"] for v in shorts]),
        "median_views_long": med([v["views"] for v in longs]),
        "shorts": len(shorts), "longs": len(longs),
        "top_videos": [{k: v[k] for k in ("title", "views", "views_per_day", "duration_s", "published_at")} for v in ranked[:5]],
        "words_in_top_titles": [w for w, n in tw.most_common(15) if n >= 2 and n > bw.get(w, 0)],
        "hashtags_used": Counter(h.lower() for v in videos for h in v["hashtags"]).most_common(12),
        "videos_with_no_tags": sum(1 for v in videos if not v["tags"]),
        "median_duration_short_s": med([v["duration_s"] for v in shorts]),
    }


def main(argv=None) -> int:
    load_dotenv(ROOT / ".env")
    cfg = load_config()
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not key:
        print("YOUTUBE_API_KEY missing in .env")
        return 1
    ledger = QuotaLedger.from_config(cfg, ROOT)
    info, videos = fetch_channel_videos(cfg["channel"]["handle"], key, ledger)
    out = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "channel": info, "summary": summarise(videos), "videos": videos}
    path = ROOT / "data" / "channel_stats.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({"channel": info, "summary": out["summary"]}, indent=2, ensure_ascii=False))
    print(f"\n-> {path.relative_to(ROOT)} | quota used today: {ledger.used_today()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
