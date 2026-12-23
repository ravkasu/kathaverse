"""Review gate for animated channels. Each channel has its OWN folders:

  channels/<ch>/review/<id>/    finished videos waiting for you (the pipeline stops here)
  channels/<ch>/approved/<id>/  you move a folder here to approve it
  channels/<ch>/uploaded/<id>/  after upload

Kept apart from the top-level review/ and approved/ so the other channel's uploader can
never pick these up. Folder contents match pipeline.review (video.mp4, metadata.json,
script.json, review.json with the video's SHA-256), so the same checks apply.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SHORT_MAX = 60.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True)
    j = json.loads(out.stdout)
    return {"duration": round(float(j["format"]["duration"]), 2),
            "resolution": [j["streams"][0]["width"], j["streams"][0]["height"]]}


def checks(meta: dict) -> list[str]:
    out = []
    if not 10 <= len(meta.get("title", "")) <= 100:
        out.append("title must be 10-100 characters")
    if not 50 <= len(meta.get("description", "")) <= 5000:
        out.append("description must be 50-5000 characters")
    if not meta.get("tags"):
        out.append("no tags")
    if meta["format"] == "short":
        if meta["duration"] > SHORT_MAX:
            out.append(f"Short is {meta['duration']} s, over {SHORT_MAX:.0f} s")
        if meta["resolution"][0] >= meta["resolution"][1]:
            out.append("Short is not vertical")
    if "Music:" not in meta.get("description", "") and meta.get("music"):
        out.append("description does not credit the music")
    return out


HASHTAG_LIMIT = 15   # YouTube ignores ALL hashtags on a video that has more than 15


def with_hashtags(description: str, first: list[str]) -> str:
    """Put the channel's fixed hashtags first on the hashtag line (no duplicates, max 15)."""
    if not first:
        return description
    lines = description.split("\n")
    idx = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].strip().startswith("#")), None)
    existing = lines[idx].split() if idx is not None else []
    seen, tags = set(), []
    for t in [*first, *existing]:
        if t.startswith("#") and t.lower() not in seen:
            seen.add(t.lower())
            tags.append(t)
    line = " ".join(tags[:HASHTAG_LIMIT])
    if idx is None:
        return description.rstrip() + "\n\n" + line
    lines[idx] = line
    return "\n".join(lines)


TITLE_MAX = 100
SHORT_TITLE_TAGS = ["#shorts", "#viral"]     # the owner's rule: #shorts first, then #viral
SHORT_ONLY = {"#shorts", "#reels", "#youtubeshorts", "#viralshorts"}


def _dedup(items: list[str]) -> list[str]:
    seen, out = set(), []
    for t in items:
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
    return out


def styled(fmt: str, title: str, description: str, tags: list[str], first: list[str]) -> tuple[str, str, list[str]]:
    """Shorts: '#shorts #viral' end the title, lead the hashtag line and the tags.
    Long videos: no Shorts hashtags (they would mislabel the video); '#viral' leads instead."""
    if fmt == "short":
        base = re.sub(r"\s*#\w+", "", title).strip()
        suffix = " " + " ".join(SHORT_TITLE_TAGS)
        if len(base) + len(suffix) > TITLE_MAX:
            base = base[:TITLE_MAX - len(suffix)].rstrip()
        title = base + suffix
        first = _dedup(SHORT_TITLE_TAGS + first)
        tags = _dedup(["shorts", "viral"] + tags)
    else:
        first = _dedup(["#viral"] + [t for t in first if t.lower() not in SHORT_ONLY])
        lines = description.split("\n")
        for i in range(len(lines) - 1, -1, -1):          # drop Shorts tags already on the line
            if lines[i].strip().startswith("#"):
                lines[i] = " ".join(t for t in lines[i].split() if t.lower() not in SHORT_ONLY)
                break
        description = "\n".join(lines)
        tags = _dedup(["viral"] + tags)
    return title, with_hashtags(description, first), tags


def metadata(ep: dict, item: dict, video: Path, channel: str, first_tags: list[str] | None = None) -> dict:
    info = probe(video)
    title, description, tags = styled(item["format"], item["title"], item["description"], item["tags"], first_tags or [])
    meta = {
        "script_id": item["id"], "episode_id": ep["id"], "channel": channel,
        "format": item["format"], "title": title,
        "description": description,
        "tags": tags, "contains_synthetic_media": bool(ep.get("contains_synthetic_media")),
        "made_for_kids": bool(ep.get("made_for_kids", False)), **info,
        "music": {"file": ep.get("music_file"), "credit": ep.get("music_credit")} if ep.get("music_file") else None,
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if item["format"] == "short":
        from .shorts import LAYOUT          # lets the Mac tell new-layout Shorts from old ones
        meta["short_layout"] = LAYOUT
    meta["checks"] = checks(meta)
    return meta


def chapter_block(chapters: list[dict], timeline: list[dict]) -> str:
    """'0:00 Title' lines from the real scene start times."""
    starts = {t["scene"]: t["start"] for t in timeline}
    lines = []
    for c in chapters:
        if c["scene"] in starts:
            s = int(round(starts[c["scene"]]))
            lines.append(f"{s // 60}:{s % 60:02d} {c['title']}")
    return "\n".join(lines)


def with_chapters(description: str, chapters: list[dict], timeline: list[dict]) -> str:
    """Replace the lines under '⏱️ Chapters' with timings from this render."""
    block = chapter_block(chapters, timeline)
    if not block or "⏱️ Chapters" not in description:
        return description
    head, rest = description.split("⏱️ Chapters", 1)
    rest_lines = rest.lstrip("\n").split("\n")
    i = 0
    while i < len(rest_lines) and re.match(r"^\d{1,2}:\d{2}\s", rest_lines[i]):
        i += 1
    return head + "⏱️ Chapters\n" + block + "\n" + "\n".join(rest_lines[i:])


def items_for(ep: dict, work: Path) -> list[dict]:
    """The episode and its Shorts, with where their renders are."""
    description = ep["description"]
    tl = work / "render" / "timeline.json"
    if ep.get("chapters") and tl.exists():
        description = with_chapters(description, ep["chapters"], json.loads(tl.read_text()))
    out = [{"id": ep["id"], "format": "long", "title": ep["title"], "description": description,
            "tags": ep["tags"], "video": work / "render" / "video.mp4", "thumb": work / "render" / "thumbnail.jpg",
            "script": ep}]
    for s in ep.get("shorts", []):
        out.append({"id": s["id"], "format": "short", "title": s["title"], "description": s["description"],
                    "tags": s["tags"], "video": work / "shorts" / f"{s['id']}.mp4", "thumb": None,
                    "script": {**s, "episode_id": ep["id"]}})
    return out


def submit(ep: dict, channel_root: Path, work: Path, first_tags: list[str] | None = None) -> list[tuple[str, Path | None, list[str]]]:
    """Copy finished renders into channels/<ch>/review/. Returns (id, folder or None, problems)."""
    channel = channel_root.name
    results = []
    for it in items_for(ep, work):
        if not it["video"].exists():
            results.append((it["id"], None, ["not rendered yet"]))
            continue
        taken = [s for s in ("approved", "uploaded") if (channel_root / s / it["id"]).exists()]
        if taken:
            results.append((it["id"], None, [f"already in {taken[0]}/: give a new version a new id"]))
            continue
        dest = channel_root / "review" / it["id"]
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        shutil.copy2(it["video"], dest / "video.mp4")
        if it["thumb"] and it["thumb"].exists():
            shutil.copy2(it["thumb"], dest / "thumbnail.jpg")
        timeline = work / "render" / "timeline.json"
        if it["format"] == "long" and timeline.exists():
            shutil.copy2(timeline, dest / "timeline.json")      # lets the website add chapter headings
        meta = metadata(ep, it, dest / "video.mp4", channel, first_tags)
        (dest / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
        (dest / "script.json").write_text(json.dumps(it["script"], indent=2, ensure_ascii=False))
        (dest / "review.json").write_text(json.dumps({
            "script_id": it["id"], "submitted_at": meta["built_at"], "status": "in_review",
            "video_sha256": sha256(dest / "video.mp4")}, indent=2))
        results.append((it["id"], dest, meta["checks"]))
    page(channel_root)
    return results


def page(channel_root: Path) -> Path:
    """channels/<ch>/review/index.html: every video waiting for review, with its title and description."""
    review = channel_root / "review"
    review.mkdir(parents=True, exist_ok=True)
    cards = []
    for d in sorted(p for p in review.iterdir() if p.is_dir()):
        meta = json.loads((d / "metadata.json").read_text())
        vertical = meta["format"] == "short"
        warn = "".join(f"<li>{html.escape(c)}</li>" for c in meta.get("checks", []))
        thumb = (f'<img src="{d.name}/thumbnail.jpg" alt="thumbnail">' if (d / "thumbnail.jpg").exists() else "")
        cards.append(f"""
<section class="card{' short' if vertical else ''}">
  <video controls preload="metadata" src="{d.name}/video.mp4"></video>
  <div class="info">
    <p class="kind">{'Short' if vertical else 'Episode'} · {meta['duration']:.0f} s · {d.name}</p>
    <h2>{html.escape(meta['title'])}</h2>
    {thumb}
    {f'<ul class="warn">{warn}</ul>' if warn else ''}
    <details><summary>Description and tags</summary><pre>{html.escape(meta['description'])}</pre>
    <p class="tags">{html.escape(', '.join(meta['tags']))}</p></details>
    <p class="how">To approve: move <code>review/{d.name}</code> to <code>approved/</code>.</p>
  </div>
</section>""")
    out = review / "index.html"
    out.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Kathaverse review</title>
<style>
:root {{ --bg:#0d0f33; --card:#1c2060; --ink:#fdf3e3; --muted:#c9c3e6; --gold:#ffd34d; --red:#ff6b6b; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.5 -apple-system,system-ui,sans-serif; }}
header {{ padding:24px 16px; max-width:1100px; margin:auto; }} h1 {{ color:var(--gold); margin:0; }}
main {{ max-width:1100px; margin:auto; padding:0 16px 48px; display:grid; gap:20px; }}
.card {{ background:var(--card); border-radius:16px; padding:16px; display:grid; gap:16px;
        grid-template-columns:minmax(0,1.6fr) minmax(0,1fr); }}
.card.short {{ grid-template-columns:minmax(0,320px) minmax(0,1fr); }}
video {{ width:100%; border-radius:10px; background:#000; }} img {{ width:100%; border-radius:8px; }}
h2 {{ margin:4px 0 12px; font-size:20px; }} .kind,.tags,.how {{ color:var(--muted); font-size:14px; }}
pre {{ white-space:pre-wrap; font:14px/1.5 inherit; color:var(--muted); }} .warn {{ color:var(--red); }}
@media (max-width:700px) {{ .card,.card.short {{ grid-template-columns:1fr; }} }}
</style></head><body><header><h1>Kathaverse: waiting for your review</h1>
<p>Nothing here is uploaded. Watch each one; approve by moving its folder to <code>approved/</code>.</p></header>
<main>{''.join(cards) or '<p>Nothing waiting.</p>'}</main></body></html>""")
    return out
