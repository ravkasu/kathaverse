"""Gather media for one script: python -m pipeline.media <script_id> [--no-download]

Writes work/<id>/media.json (clips, narration, captions, music, credits, warnings).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from pipeline.config import ROOT, load_config
from pipeline.script.validate import check_file

from . import captions, footage, music, preview, voice


def build(cfg, script: dict, root: Path = ROOT, download=True, search=None, keys=None,
          downloader=footage.download, tts=None, transcriber=None, probe=voice.probe_duration,
          photo_search=None) -> dict:
    fmt = cfg["formats"][script["format"]]
    work = root / cfg["paths"]["work_dir"] / script["id"]
    work.mkdir(parents=True, exist_ok=True)
    manifest = {"script_id": script["id"], "format": script["format"],
                "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "sections": [], "narration": [], "captions": None, "music": None,
                "credits": [], "warnings": []}

    # 1. Footage
    if script.get("stock_fallback") is False:
        keys = {}  # real photos only for this video
    chosen, warns = footage.choose_clips(script["sections"], script["format"], fmt,
                                         search=search, keys=keys,
                                         providers=tuple(cfg["style"]["footage"]["providers"]),
                                         photo_search=photo_search,
                                         prefer_tags=cfg["style"]["footage"].get("prefer_tags", []),
                                         avoid_tags=cfg["style"]["footage"].get("avoid_tags", []),
                                         alternates=(alternates := {}))
    manifest["warnings"] += warns
    cache_dir = root / "data" / "cache" / "footage"
    for sec in script["sections"]:
        entry = {"id": sec["id"], "duration": sec["duration"], "clip": None}
        if sec["id"] in chosen:
            clip, match = chosen[sec["id"]]
            entry["clip"] = {**clip.to_dict(), "match": match, "path": None}
            if download:
                tried = [(clip, match)] + alternates.get(sec["id"], [])[:4]
                for n, (cand, cmatch) in enumerate(tried):
                    try:
                        path = str(downloader(cand, cache_dir))
                    except Exception as exc:
                        manifest["warnings"].append(f"section '{sec['id']}': download failed ({cand.provider} {cand.id}): {str(exc)[:120]}")
                        continue
                    if n:
                        manifest["warnings"].append(f"section '{sec['id']}': used backup {cand.provider} {cand.id} ({cmatch})")
                    clip, match = cand, cmatch
                    entry["clip"] = {**clip.to_dict(), "match": match, "path": path}
                    break
            if clip.provider == "wikimedia":
                credit = f"Photo: {clip.author}, {clip.license}, via Wikimedia Commons ({clip.page_url})"
            else:
                credit = f"Video: {clip.author} on {clip.provider.title()} ({clip.page_url})"
            if credit not in manifest["credits"]:
                manifest["credits"].append(credit)
        manifest["sections"].append(entry)

    # A section with no visual left reuses one of this video's real visuals (round-robin,
    # skipping its neighbours' so the same picture doesn't sit twice in a row), rather than failing.
    have = [e["clip"] for e in manifest["sections"] if e["clip"] and e["clip"].get("path")]
    by_id = {s["id"]: s for s in script["sections"]}
    for i, e in enumerate(manifest["sections"]):
        pq = by_id[e["id"]].get("photo_query") or {}
        must = (pq.get("must_contain") or "").lower()
        same_place = [c for c in have if must and must in (c.get("tags") or "").lower()] if must else have
        if not e["clip"] or not e["clip"].get("path"):
            if not same_place:
                manifest["warnings"].append(f"section '{e['id']}': no photo of '{must}' available")
                continue
            near = {manifest["sections"][j]["clip"]["path"] for j in (i - 1, i + 1)
                    if 0 <= j < len(manifest["sections"]) and manifest["sections"][j]["clip"]
                    and manifest["sections"][j]["clip"].get("path")}
            pool = same_place
            pick = next((c for c in pool[i % len(pool):] + pool[:i % len(pool)] if c["path"] not in near), pool[0])
            e["clip"] = {**pick, "reused": True}
            manifest["warnings"].append(f"section '{e['id']}': no visual left, reused a real photo from this video")

    # 2. Narration + captions (only when the script asks for voice)
    if script["voice"]:
        v = cfg["style"]["voice"]
        manifest["narration"] = voice.synthesize(script["sections"], v["voice_name"], v["rate"],
                                                 work / "voice", say=tts, probe=probe)
        if cfg["style"]["captions"]["burn_in"] and manifest["narration"]:
            all_chunks, t = [], 0.0
            starts = {}
            for sec in script["sections"]:
                starts[sec["id"]] = t
                t += sec["duration"]
            for n in manifest["narration"]:
                words = (transcriber or captions.transcribe_words)(Path(n["path"]), cfg["style"]["captions"]["model"])
                narration = next(s["narration"] for s in script["sections"] if s["id"] == n["section"])
                words = captions.align_to_text(words, narration)
                all_chunks += captions.offset(captions.chunk_words(words), starts[n["section"]])
                sec_dur = next(s["duration"] for s in script["sections"] if s["id"] == n["section"])
                if n["duration"] > sec_dur:
                    manifest["warnings"].append(f"section '{n['section']}': narration {n['duration']}s is longer than section {sec_dur}s")
            srt = work / "captions.srt"
            srt.write_text(captions.to_srt(all_chunks))
            (work / "captions.json").write_text(json.dumps(all_chunks, indent=2, ensure_ascii=False))
            manifest["captions"] = {"srt": str(srt), "chunks": len(all_chunks)}

    # 3. Music
    if cfg["style"]["music"]["enabled"]:
        track, mw = music.pick_track(root / cfg["style"]["music"]["folder"], script["id"], script.get("music_mood", ""),
                                       pin=script.get("music_file"))
        manifest["music"] = track
        manifest["warnings"] += mw
        if track:
            manifest["credits"].append(f"Music: {track['title']} by {track['artist']} ({track['source']})")

    (work / "media.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    return manifest


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script_id")
    p.add_argument("--no-download", action="store_true", help="choose clips but don't download")
    a = p.parse_args(argv)
    load_dotenv(ROOT / ".env")
    cfg = load_config()
    path = ROOT / cfg["paths"]["scripts_dir"] / f"{a.script_id}.json"
    errs, _ = check_file(path, cfg)
    if errs:
        print("Script is invalid; run: python -m pipeline.script validate")
        return 1
    script = json.loads(path.read_text())
    m = build(cfg, script, download=not a.no_download)

    for s in m["sections"]:
        c = s["clip"]
        if c:
            shape = "portrait" if c["height"] > c["width"] else "landscape"
            length = "photo" if c["kind"] == "photo" else f"{c['duration']:.0f}s"
            print(f"{s['id']:10} {c['provider']:9} {c['width']}x{c['height']} {shape:9} {length:>5} "
                  f"{c['match']:10} '{c['query']}'  {c['page_url']}")
            if c.get("tags"):
                print(f"{'':10} tags/title: {c['tags'][:110]}")
        else:
            print(f"{s['id']:10} NO CLIP")
    print(f"narration: {len(m['narration'])} files | captions: {m['captions'] and m['captions']['chunks']} | "
          f"music: {m['music']['file'] if m['music'] else 'none'}")
    for w in m["warnings"]:
        print(f"WARNING: {w}")
    work = ROOT / cfg["paths"]["work_dir"] / a.script_id
    if not a.no_download:
        sheet = preview.contact_sheet(m, work / "contact_sheet.jpg")
        print(f"contact sheet: {sheet.relative_to(ROOT)}")
        page = preview.html_preview(m, script, work / "review.html")
        print(f"review page:   {page.relative_to(ROOT)}  (open it in a browser)")
    print(f"\n-> {cfg['paths']['work_dir']}/{a.script_id}/media.json")
    return 0 if all(s["clip"] for s in m["sections"]) else 2


if __name__ == "__main__":
    sys.exit(main())
