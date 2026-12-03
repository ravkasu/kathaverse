"""Choose and download one visual (stock video or real photo) per script section.

Sections with a `photo_query` ({"query", "must_contain"}) name a real place: we first look
for a real, freely licensed photo of it on Wikimedia Commons. Everything else gets stock
video. Sections with the fewest good options are filled first so they don't lose their
only matching clip to an earlier section.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests

from .providers import COMMONS_UA, PROVIDERS, Clip, ProviderError, search_wikimedia


def _tagset(clip: Clip) -> set[str]:
    return {w for t in clip.tags.lower().split(",") for w in t.strip().split()} | \
           {t.strip() for t in clip.tags.lower().split(",")}


def matches_query(clip: Clip, query: str) -> bool:
    """True if every meaningful word of the query is in the clip's tags.

    Stock search engines match loosely ('kedarnath temple' returns Kyoto pagodas for
    'temple'), so 'specific' must be earned by the tags, not by the search alone.
    """
    words = [w for w in query.lower().split() if len(w) > 3]
    tags = _tagset(clip)
    return bool(words) and all(w in tags for w in words)


def score(clip: Clip, need_seconds: float, want_portrait: bool, target_short_side: int, query_rank: int,
          prefer_tags=(), avoid_tags=()) -> float | None:
    """Higher is better; None means the clip must not be used."""
    tags = _tagset(clip)
    if any(t in tags for t in avoid_tags):
        return None
    s = 0.0
    if any(t in tags for t in prefer_tags):
        s += 2.5
    if clip.portrait == want_portrait:
        s += 3
    elif min(clip.width, clip.height) >= 2160:   # 4K landscape can be cropped to 9:16 without much loss
        s += 1.5
    if min(clip.width, clip.height) >= target_short_side:
        s += 2
    if clip.duration >= need_seconds:
        s += 2
    elif clip.duration >= need_seconds * 0.6:    # can be slowed slightly
        s += 0.5
    s += max(0, 3 - query_rank)                  # earlier (more specific) queries win
    return s


def _video_candidates(sec, active, keys, orientation, target, search, cache, warnings):
    out = []  # (clip, rank)
    for rank, q in enumerate(sec["footage_query"]):
        for p in active:
            if (p, q) not in cache:
                fn = search[p] if search and p in search else PROVIDERS[p][0]
                try:
                    cache[(p, q)] = fn(q, keys[p], orientation, target)
                except ProviderError as exc:
                    warnings.append(str(exc))
                    cache[(p, q)] = []
            out += [(c, rank) for c in cache[(p, q)]]
    return out


def choose_clips(sections, fmt_name, fmt, search=None, keys=None, providers=("pexels", "pixabay"),
                 photo_search=None, prefer_tags=(), avoid_tags=(), alternates: dict | None = None):
    """Return ({section_id: (Clip, match)}, warnings). `match` is 'real-photo', 'specific' or 'generic'."""
    keys = keys if keys is not None else {name: os.getenv(env, "").strip() for name, (_, env) in PROVIDERS.items()}
    active = [p for p in providers if keys.get(p)]
    warnings: list[str] = []
    want_portrait = fmt_name == "short"
    orientation = "portrait" if want_portrait else "landscape"
    target = min(fmt["resolution"])
    photo_search = photo_search or search_wikimedia
    if not active:
        warnings.append("No footage provider key set (PEXELS_API_KEY / PIXABAY_API_KEY in .env)")

    cache: dict = {}
    photo_cache: dict = {}   # one Commons search per (query, must_contain), shared by all sections
    options: dict[str, list[tuple[Clip, str, float]]] = {}
    for sec in sections:
        opts = []
        pq = sec.get("photo_query")
        if pq:
            try:
                key = (pq["query"], pq["must_contain"])
                if key not in photo_cache:
                    photo_cache[key] = photo_search(pq["query"], pq["must_contain"])
                found = photo_cache[key]
                excl = [w.lower() for w in pq.get("exclude", [])]
                if excl:
                    found = [c for c in found if not any(w in c.tags.lower() for w in excl)]
                if pq.get("pin"):  # reviewer locked a specific Commons file
                    found = [c for c in found if c.tags.lower() == pq["pin"].lower()]
                for i, c in enumerate(found):
                    opts.append((c, "real-photo", 100.0 - i))  # real photos of the named place always win
            except ProviderError as exc:
                warnings.append(str(exc))
            if not opts:
                warnings.append(f"section '{sec['id']}': no freely licensed photo of '{pq['must_contain']}' found")
        for c, rank in _video_candidates(sec, active, keys, orientation, target, search, cache, warnings):
            # Tags without the query's words: treat as a weak, generic match.
            relevant = not c.tags or matches_query(c, c.query)
            eff_rank = rank if relevant else rank + 3
            sc = score(c, sec["duration"], want_portrait, target, eff_rank, prefer_tags, avoid_tags)
            if sc is None:
                continue
            opts.append((c, "specific" if rank == 0 and relevant else "generic", sc))
        opts.sort(key=lambda o: o[2], reverse=True)
        options[sec["id"]] = opts

    def scarcity(sec):
        top = [o for o in options[sec["id"]] if o[1] in ("real-photo", "specific")]
        return (len(top) if top else 10_000, sections.index(sec))

    used: set[tuple[str, str]] = set()
    chosen = {}
    for sec in sorted(sections, key=scarcity):
        pick = next((o for o in options[sec["id"]] if (o[0].provider, o[0].id) not in used), None)
        if pick is None:
            warnings.append(f"section '{sec['id']}': no visual found for {sec['footage_query']}")
            continue
        clip, match, _ = pick
        used.add((clip.provider, clip.id))
        chosen[sec["id"]] = (clip, match)
        if match == "generic":
            warnings.append(f"section '{sec['id']}': generic clip ('{clip.query}'); "
                            f"on-screen text must not claim it shows '{sec['footage_query'][0]}'")
        if clip.kind == "video" and clip.duration < sec["duration"]:
            warnings.append(f"section '{sec['id']}': clip is {clip.duration:.0f}s, section needs {sec['duration']}s")
    if alternates is not None:  # ranked backups per section, used if a download fails
        for sec in sections:
            alternates[sec["id"]] = [(c, m) for c, m, _ in options[sec["id"]]
                                     if (c.provider, c.id) not in used]
    return {s["id"]: chosen[s["id"]] for s in sections if s["id"] in chosen}, warnings


def download(clip: Clip, cache_dir: Path, session=None, retries=3, backoff=5.0, sleep=time.sleep,
             polite_delay: float = 4.0) -> Path:
    """Download once into the cache (Pixabay requires caching; also saves requests)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    ext = ".jpg" if clip.kind == "photo" else ".mp4"
    path = cache_dir / f"{clip.provider}-{clip.id}-{clip.width}x{clip.height}{ext}"
    if path.exists() and path.stat().st_size > 0:
        return path
    session = session or requests
    headers = {"User-Agent": COMMONS_UA} if clip.provider == "wikimedia" else {}
    if clip.provider == "wikimedia" and polite_delay:
        sleep(polite_delay)  # Wikimedia rate-limits bursts from scripts
    tmp = path.with_suffix(".part")
    for attempt in range(retries + 1):
        with session.get(clip.download_url, stream=True, timeout=60, headers=headers) as r:
            if getattr(r, "status_code", 200) == 429 and attempt < retries:
                wait = float((getattr(r, "headers", None) or {}).get("Retry-After", 0) or 0) or backoff * (2 ** attempt)
                sleep(min(wait, 60))
                continue
            r.raise_for_status()
            ctype = (getattr(r, "headers", None) or {}).get("Content-Type", "")
            if ctype and not ctype.startswith(("image/", "video/", "application/octet-stream")):
                raise ProviderError(f"expected media but got '{ctype}' from {clip.provider}")
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        tmp.replace(path)
        return path
    raise ProviderError(f"{clip.provider} kept rate-limiting the download")
