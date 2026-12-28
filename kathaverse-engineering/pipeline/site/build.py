"""Collect approved/uploaded videos and write the site."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from . import pages

CHAPTER = re.compile(r"^\s*(\d{1,2}):(\d{2})\s+(.+?)\s*$")
HASHTAG_LINE = re.compile(r"^\s*#\w")


def chapters(description: str) -> list[dict]:
    out = []
    for line in description.splitlines():
        m = CHAPTER.match(line)
        if m:
            out.append({"t": int(m.group(1)) * 60 + int(m.group(2)), "title": m.group(3)})
    return out


def clean_description(description: str) -> str:
    """Description without the chapter list and hashtag line (shown separately on the page)."""
    keep = [l for l in description.splitlines()
            if not CHAPTER.match(l) and not HASHTAG_LINE.match(l) and l.strip() != "⏱️ Chapters"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip()


def hashtags(description: str) -> list[str]:
    for line in reversed(description.splitlines()):
        if HASHTAG_LINE.match(line):
            return line.split()
    return []


def story(script: dict, timeline: list[dict] | None) -> list[dict]:
    """The episode as a blog post: sections (by chapter when we know the timings) of narration and dialogue."""
    scenes = script.get("scenes", [])
    if not scenes:
        return []
    starts = {t["scene"]: t["start"] for t in (timeline or [])}
    chaps = chapters(script.get("description", ""))
    sections: list[dict] = []
    for sc in scenes:
        heading = None
        if chaps and sc["id"] in starts:
            current = [c for c in chaps if c["t"] <= starts[sc["id"]] + 0.5]
            heading = current[-1]["title"] if current else None
        if not sections or (heading and heading != sections[-1]["heading"]):
            sections.append({"heading": heading, "t": starts.get(sc["id"]), "blocks": []})
        lines = []
        narr = sc.get("narration", "")
        narr = " ".join(narr) if isinstance(narr, list) else narr.strip()
        dia = [d for d in sc.get("dialogue", []) if d.get("text", "").strip()]
        n = [{"kind": "narration", "text": narr}] if narr else []
        d = [{"kind": "dialogue", "speaker": x["speaker"], "text": x["text"]} for x in dia]
        lines = d + n if sc.get("narration_after") else n + d
        sections[-1]["blocks"].extend(lines)
    return [s for s in sections if s["blocks"]]


def link_or_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.stat().st_size == src.stat().st_size:
        return
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)          # no extra disk space for big videos
    except OSError:
        shutil.copy2(src, dst)


def poster(video: Path, out: Path, at: float = 2.0) -> Path | None:
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", str(video), "-frames:v", "1",
                        "-q:v", "3", str(out)], capture_output=True)
    return out if p.returncode == 0 and out.exists() else None


def collect(channel_root: Path, repo: Path) -> list[dict]:
    """Every approved/uploaded video, newest episode first."""
    videos = []
    for stage in ("uploaded", "approved"):
        d = channel_root / stage
        if not d.exists():
            continue
        # Uploaded videos stay on the site after their video.mp4 is deleted to free disk space.
        for f in sorted(p for p in d.iterdir() if p.is_dir() and
                        ((p / "video.mp4").exists() or (stage == "uploaded" and (p / "upload.json").exists()))):
            meta = json.loads((f / "metadata.json").read_text())
            script = json.loads((f / "script.json").read_text()) if (f / "script.json").exists() else {}
            up = json.loads((f / "upload.json").read_text()) if (f / "upload.json").exists() else {}
            tl_path = f / "timeline.json"
            if not tl_path.exists():
                tl_path = repo / "work" / meta.get("episode_id", f.name) / "render" / "timeline.json"
            timeline = json.loads(tl_path.read_text()) if tl_path.exists() else None
            rec = json.loads((f / "review.json").read_text()) if (f / "review.json").exists() else {}
            videos.append({
                "id": f.name, "folder": f, "stage": stage, "meta": meta, "script": script,
                "format": meta["format"], "title": meta["title"], "description": meta["description"],
                "episode_id": meta.get("episode_id", f.name), "episode": script.get("episode"),
                "duration": meta.get("duration"), "youtube": up.get("url"), "publish_at": up.get("publish_at"),
                "hidden": bool(up.get("hide_from_site")),
                "approved_at": rec.get("approved_at"), "timeline": timeline,
            })
    videos.sort(key=lambda v: (v["format"] != "long", -(v["episode"] or 0), v["id"]))
    return videos


def is_live(v: dict, now: str) -> bool:
    """Uploaded to YouTube and already past its publish time. "hide_from_site": true in upload.json keeps
    a video off the site, e.g. one that YouTube can't play."""
    return not v.get("hidden") and v["stage"] == "uploaded" and bool(v.get("youtube")) and bool(v.get("publish_at")) and v["publish_at"] <= now


def youtube_id(url: str) -> str:
    return url.rstrip("/").rsplit("/", 1)[-1].split("?")[0]


def build(channel_key: str, repo: Path, out_root: Path | None = None, public: bool = False) -> Path:
    """public=True: only videos already public on YouTube, played through the YouTube embed
    (no video files copied), with links to the privacy policy and terms pages."""
    channel_root = repo / "channels" / channel_key
    manifest = json.loads((channel_root / "manifest.json").read_text())
    out = out_root or (repo / "site" / (f"{channel_key}-public" if public else channel_key))
    out.mkdir(parents=True, exist_ok=True)
    (out / "watch").mkdir(exist_ok=True)
    (out / "media").mkdir(exist_ok=True)
    videos = collect(channel_root, repo)
    if public:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        videos = [v for v in videos if is_live(v, now)]
    else:                                       # the local preview plays the files themselves
        videos = [v for v in videos if (v["folder"] / "video.mp4").exists()]

    (out / "assets").mkdir(exist_ok=True)
    for name in ("logo.png", "banner.png"):
        src = repo / "assets" / channel_key / name
        if src.exists():
            shutil.copy2(src, out / "assets" / name)
    (out / "assets" / "site.css").write_text(pages.CSS)
    (out / "assets" / "site.js").write_text(pages.JS)

    for v in videos:
        thumb = v["folder"] / "thumbnail.jpg"
        if public:
            vid = youtube_id(v["youtube"])
            v["embed"] = f"https://www.youtube-nocookie.com/embed/{vid}"
            v["src"] = None
        else:
            link_or_copy(v["folder"] / "video.mp4", out / "media" / f"{v['id']}.mp4")
            v["src"] = f"media/{v['id']}.mp4"
        if thumb.exists():
            shutil.copy2(thumb, out / "media" / f"{v['id']}.jpg")
            v["poster"] = f"media/{v['id']}.jpg"
        elif public:
            v["poster"] = f"https://i.ytimg.com/vi/{youtube_id(v['youtube'])}/hqdefault.jpg"
        else:
            p = poster(v["folder"] / "video.mp4", out / "media" / f"{v['id']}-poster.jpg")
            v["poster"] = f"media/{p.name}" if p else None
        v["chapters"] = chapters(v["description"])
        v["story"] = story(v["script"], v["timeline"]) if v["format"] == "long" else []
        v["about"] = clean_description(v["description"])
        v["hashtags"] = hashtags(v["description"])

    site = {"name": manifest.get("channel", channel_key), "key": channel_key,
            "youtube": "https://www.youtube.com/@Kathaversetvstudio" if channel_key == "kathaverse" else None,
            "built": datetime.now().strftime("%d %b %Y"), "public": public,
            "episodes": sorted(({"id": v["id"], "number": v["episode"] or 0, "title": v["title"]}
                                for v in videos if v["format"] == "long"), key=lambda x: x["number"])}
    (out / "index.html").write_text(pages.index(site, videos))
    for v in videos:
        (out / "watch" / f"{v['id']}.html").write_text(pages.watch(site, v, videos))
    # drop pages/media for videos that are no longer approved or uploaded
    keep = {v["id"] for v in videos}
    for f in (out / "watch").glob("*.html"):
        if f.stem not in keep:
            f.unlink()
    for f in (out / "media").glob("*"):
        if f.stem.removesuffix("-poster") not in keep:
            f.unlink()
    return out / "index.html"


def esc(s) -> str:
    return html.escape(str(s or ""))
