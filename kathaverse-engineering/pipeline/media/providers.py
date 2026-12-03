"""Stock video providers. Each returns a list of normalised Clip candidates.

Pexels:  200 requests/hour, 20,000/month. Free commercial use (Pexels License).
Pixabay: 100 requests/minute; results must be cached, no hotlinking (Pixabay Content License).
To add a provider, write a function with the same signature and register it in PROVIDERS.
"""
from __future__ import annotations

import html
import os
import re
import time
from dataclasses import asdict, dataclass

import requests


class ProviderError(RuntimeError):
    pass


@dataclass
class Clip:
    provider: str
    id: str
    page_url: str
    author: str
    author_url: str
    width: int
    height: int
    duration: float
    download_url: str
    license: str
    query: str = ""
    kind: str = "video"          # "video" or "photo"
    tags: str = ""

    @property
    def portrait(self) -> bool:
        return self.height > self.width

    def to_dict(self) -> dict:
        return asdict(self)


def _pick_file(files: list[dict], target_short_side: int) -> dict | None:
    """Smallest MP4 rendition whose short side is >= target; else the largest available."""
    mp4 = [f for f in files if f.get("width") and f.get("height") and f.get("link")
           and f.get("file_type", "video/mp4") == "video/mp4"]
    if not mp4:
        return None
    ok = [f for f in mp4 if min(f["width"], f["height"]) >= target_short_side]
    if ok:
        return min(ok, key=lambda f: f["width"] * f["height"])
    return max(mp4, key=lambda f: f["width"] * f["height"])


def search_pexels(query, api_key, orientation, target_short_side=1080, per_page=15, session=None) -> list[Clip]:
    session = session or requests
    r = session.get("https://api.pexels.com/videos/search",
                    headers={"Authorization": api_key},
                    params={"query": query, "orientation": orientation, "per_page": per_page},
                    timeout=20)
    if r.status_code == 429:
        raise ProviderError("Pexels rate limit reached (200/hour)")
    if r.status_code != 200:
        raise ProviderError(f"Pexels search failed ({r.status_code})")
    clips = []
    for v in r.json().get("videos", []):
        f = _pick_file(v.get("video_files", []), target_short_side)
        if not f:
            continue
        clips.append(Clip("pexels", str(v["id"]), v.get("url", ""), v.get("user", {}).get("name", ""),
                          v.get("user", {}).get("url", ""), f["width"], f["height"], float(v.get("duration", 0)),
                          f["link"], "Pexels License (free commercial use)", query))
    return clips


def search_pixabay(query, api_key, orientation, target_short_side=1080, per_page=20, session=None) -> list[Clip]:
    session = session or requests
    r = session.get("https://pixabay.com/api/videos/",
                    params={"key": api_key, "q": query[:100], "per_page": per_page, "safesearch": "true"},
                    timeout=20)
    if r.status_code == 429:
        raise ProviderError("Pixabay rate limit reached (100/minute)")
    if r.status_code != 200:
        raise ProviderError(f"Pixabay search failed ({r.status_code})")
    clips = []
    for h in r.json().get("hits", []):
        tags = h.get("tags", "")
        if "ai generated" in tags.lower():
            continue  # not real footage; would also need the synthetic-media disclosure
        files = [{"width": v.get("width"), "height": v.get("height"), "link": v.get("url")}
                 for v in (h.get("videos") or {}).values()]
        f = _pick_file(files, target_short_side)
        if not f:
            continue
        clip = Clip("pixabay", str(h["id"]), h.get("pageURL", ""), h.get("user", ""),
                    f"https://pixabay.com/users/{h.get('user', '')}-{h.get('user_id', '')}/",
                    f["width"], f["height"], float(h.get("duration", 0)), f["link"],
                    "Pixabay Content License (free commercial use)", query, tags=tags)
        # Pixabay has no orientation filter for video; drop mismatches here.
        if orientation == "portrait" and not clip.portrait and clip.height < 2160:
            continue
        clips.append(clip)
    return clips


# --- Wikimedia Commons: real photos of named places (no key) ---------------------------
# Only licences that allow commercial use without share-alike obligations on the video.
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia's bot policy asks for a contact in the User-Agent. Set WIKIMEDIA_CONTACT in .env
# (a URL or email of yours) to be a good citizen; without it a generic UA is sent.
COMMONS_UA = "yt-pipeline/0.1 ({}) python-requests".format(
    os.getenv("WIKIMEDIA_CONTACT", "").strip() or "personal content pipeline")
# Always download a scaled thumbnail: originals are rate-limited (HTTP 429) for scripts.
COMMONS_THUMB_WIDTH = 1920
ALLOWED_LICENSE = re.compile(r"^(CC0( 1\.0)?|Public domain|CC BY \d\.\d|GODL-India)$")


def _strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


# Photos of a place, not of food, maps, signs or souvenirs that happen to share its name.
AVOID_PHOTO_WORDS = ("food", "map", "logo", "plan", "diagram", "stamp", "ticket", "coin", "menu",
                     "signboard", "sign board", "poster", "book", "prasad", "pune",
                     # photos of real, named people (politicians, officials, events) are never used
                     "prime minister", "minister", "president", "governor", "narendra", "modi",
                     "inaugurat", "visit of", "visits", "pays obeisance", "offers prayers")


THUMB_STEPS = (1920, 1280, 960)   # Wikimedia's standard thumbnail widths


def scaled_url(original_url: str, width: int, steps=THUMB_STEPS) -> str | None:
    """Thumbnail URL at the largest standard width smaller than the original (never the original:
    scripts fetching originals get HTTP 429)."""
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons)/([0-9a-f])/([0-9a-f]{2})/([^?]+)", original_url or "")
    step = next((w for w in steps if w < width), None)
    if not m or not step:
        return None
    base, a, ab, name = m.groups()
    return f"{base}/thumb/{a}/{ab}/{name}/{step}px-{name}"


def search_wikimedia(query, must_contain, thumb_width=COMMONS_THUMB_WIDTH, limit=30, session=None,
                     avoid_words=AVOID_PHOTO_WORDS) -> list[Clip]:
    """Photos whose file title contains `must_contain` (e.g. 'badrinath'), best first."""
    session = session or requests
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": thumb_width,
    }
    for attempt in range(4):
        r = session.get(COMMONS_API, headers={"User-Agent": COMMONS_UA}, timeout=30, params=params)
        if r.status_code != 429:
            break
        time.sleep(5 * (2 ** attempt))   # polite backoff: 5, 10, 20 s
    if r.status_code != 200:
        raise ProviderError(f"Wikimedia search failed ({r.status_code})")
    out = []
    for p in (r.json().get("query", {}).get("pages", {}) or {}).values():
        title = p.get("title", "")
        if must_contain.lower() not in title.lower():
            continue
        if any(w in title.lower() for w in avoid_words):
            continue
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not ALLOWED_LICENSE.match(lic) or ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if max(w, h) < 1600:
            continue
        thumb = ii.get("thumburl") or ""
        if "/thumb/" not in thumb:          # Commons handed back the original (photo <= 1920 wide)
            thumb = scaled_url(ii.get("url", ""), w) or ""
        if not thumb:
            continue
        artist = _strip_html(meta.get("Artist", {}).get("value", "")) or "Unknown"
        out.append(Clip("wikimedia", str(p.get("pageid")), ii.get("descriptionurl", ""), artist[:80],
                        ii.get("descriptionurl", ""), w, h, 0.0, thumb,
                        lic, query, kind="photo", tags=title[5:]))
    words = [w for w in query.lower().split() if len(w) > 2]

    def rank(c: Clip):
        title = c.tags.lower()
        exact = all(w in title for w in words)          # "Badrinath Temple" beats "Badrinath ... hot springs"
        extra = len(re.findall(r"[a-z]+", title.rsplit(".", 1)[0])) - len(words)  # fewer extra words = more on-topic
        return (exact, -max(extra, 0), c.width * c.height)

    out.sort(key=rank, reverse=True)
    return out


PROVIDERS = {"pexels": (search_pexels, "PEXELS_API_KEY"), "pixabay": (search_pixabay, "PIXABAY_API_KEY")}
