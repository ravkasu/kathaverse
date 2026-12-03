"""Find recent, fast-growing YouTube videos for a query (YouTube Data API v3, API key).

Cost per query: search.list = 100 units, plus videos.list = 1 unit per 50 videos.
We only read titles and stats as a demand signal. Nothing is downloaded or reused.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import requests

API = "https://www.googleapis.com/youtube/v3"
_DUR = re.compile(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


def parse_duration(iso: str) -> int:
    m = _DUR.fullmatch(iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x) if x else 0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def _get(session, endpoint: str, params: dict) -> dict:
    resp = session.get(f"{API}/{endpoint}", params=params, timeout=20)
    if resp.status_code != 200:
        try:
            reason = resp.json()["error"]["message"]
        except Exception:
            reason = resp.text[:200]
        raise RuntimeError(f"YouTube {endpoint} failed ({resp.status_code}): {reason}")
    return resp.json()


def search_videos(query, api_key, ledger, region="IN", days=7, max_results=25,
                  session=None, now=None) -> list[dict]:
    """Recent videos for `query`, with stats and views/day. Spends quota via `ledger`."""
    session = session or requests.Session()
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

    ledger.spend("search.list")
    found = _get(session, "search", {
        "part": "snippet", "q": query, "type": "video", "order": "viewCount",
        "publishedAfter": since, "regionCode": region, "maxResults": max_results,
        "relevanceLanguage": "en", "key": api_key,
    })
    ids = [it["id"]["videoId"] for it in found.get("items", []) if it.get("id", {}).get("videoId")]
    if not ids:
        return []

    videos = []
    for i in range(0, len(ids), 50):
        ledger.spend("videos.list")
        stats = _get(session, "videos", {
            "part": "snippet,statistics,contentDetails", "id": ",".join(ids[i:i + 50]), "key": api_key,
        })
        for it in stats.get("items", []):
            sn, st = it["snippet"], it.get("statistics", {})
            published = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            age_days = max((now - published).total_seconds() / 86400, 0.25)
            views = int(st.get("viewCount", 0))
            duration = parse_duration(it.get("contentDetails", {}).get("duration", ""))
            videos.append({
                "id": it["id"],
                "title": sn["title"],
                "channel": sn["channelTitle"],
                "published_at": sn["publishedAt"],
                "views": views,
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
                "duration_s": duration,
                "is_short": 0 < duration <= 180,
                "views_per_day": round(views / age_days, 1),
                "query": query,
            })
    videos.sort(key=lambda v: v["views_per_day"], reverse=True)
    return videos
