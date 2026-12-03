"""Build the finished video: python -m pipeline.assembly <script_id>

Reads queue/scripts/<id>.json + work/<id>/media.json (run pipeline.media first) and writes
work/<id>/render/: video.mp4, thumbnail.jpg, metadata.json. Phase 6 moves it to review/.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline.config import ROOT, load_config

from . import audio, render, text, thumbnail


def section_starts(script: dict) -> dict[str, float]:
    t, out = 0.0, {}
    for s in script["sections"]:
        out[s["id"]] = round(t, 3)
        t += s["duration"]
    return out


def needs_label(sec: dict, clip: dict | None) -> bool:
    """A section naming a real place but showing other visuals gets a 'Representative' tag."""
    return bool(sec.get("photo_query")) and (not clip or clip["match"] not in ("real-photo", "specific"))


def build_metadata(script: dict, manifest: dict, info: dict) -> dict:
    desc = script["description"]
    if manifest["credits"]:
        desc += "\n\nCredits:\n" + "\n".join(f"• {c}" for c in manifest["credits"])
    synthetic = script["contains_synthetic_media"] or any(
        s["clip"] and s["clip"].get("synthetic") for s in manifest["sections"])
    return {
        "script_id": script["id"], "format": script["format"], "title": script["title"],
        "description": desc[:5000], "tags": script["tags"], "contains_synthetic_media": synthetic,
        "duration": round(info["duration"], 2), "resolution": [info["width"], info["height"]],
        "music": manifest.get("music"), "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "warnings": manifest["warnings"],
    }


def check_output(info: dict, script: dict, cfg: dict) -> list[str]:
    fmt = cfg["formats"][script["format"]]
    problems = []
    if [info["width"], info["height"]] != list(fmt["resolution"]):
        problems.append(f"resolution {info['width']}x{info['height']} != {fmt['resolution']}")
    expected = sum(s["duration"] for s in script["sections"])
    if abs(info["duration"] - expected) > 0.5:
        problems.append(f"duration {info['duration']:.2f}s != script {expected}s")
    if not info["has_audio"]:
        problems.append("no audio track")
    return problems


def build(cfg, script: dict, manifest: dict, out_dir: Path, log=print) -> dict:
    fmt_name = script["format"]
    fmt = cfg["formats"][fmt_name]
    size, fps = tuple(fmt["resolution"]), fmt["fps"]
    style = text.Style.from_config(cfg)
    stagger = cfg["style"]["text"]["line_stagger"]
    out_dir.mkdir(parents=True, exist_ok=True)
    clips = {s["id"]: s["clip"] for s in manifest["sections"]}
    segs = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for i, sec in enumerate(script["sections"]):
            t0 = time.time()
            clip = clips.get(sec["id"])
            layers = []
            boxed = bool(clip) and render.letterboxed(clip, size)
            opts = {"top_min": render.letterbox_bottom(clip, size) + 28, "scale": 0.9, "anchor": 0.0} if boxed else {}
            for j, (layer, _) in enumerate(text.section_layers(sec["on_screen_text"], fmt_name, size, cfg, style,
                                                              hook=(i == 0), **opts)):
                p = td / f"{sec['id']}_t{j}.png"
                layer.save(p)
                start = 0.1 if i == 0 else 0.2 + j * stagger
                layers.append((p, min(start, max(sec["duration"] - 1.0, 0.1))))
            if needs_label(sec, clip):
                p = td / f"{sec['id']}_label.png"
                text.label_layer("Representative visuals", fmt_name, size, cfg, style).save(p)
                layers.append((p, 0.0))
            seg = td / f"{i:02d}_{sec['id']}.mp4"
            if not clip or not clip.get("path"):
                raise RuntimeError(f"section '{sec['id']}' has no downloaded visual; run pipeline.media first")
            if clip["kind"] == "photo":
                render.render_photo(Path(clip["path"]), sec["duration"], size, fps, layers, seg)
            else:
                render.render_video(Path(clip["path"]), clip["duration"], sec["duration"], size, fps, layers, seg)
            segs.append(seg)
            log(f"  [{i + 1}/{len(script['sections'])}] {sec['id']:10} {clip['kind']:5} {time.time() - t0:5.1f}s")
        silent = render.concat(segs, td / "silent.mp4")
        total = sum(s["duration"] for s in script["sections"])
        music = manifest.get("music")
        a = audio.build(total, music["path"] if music else None, manifest.get("narration", []),
                        section_starts(script), cfg["style"]["music"]["volume"], td / "audio.m4a")
        video = audio.mux(silent, a, out_dir / "video.mp4")
    info = render.probe(video)
    thumbnail.make(manifest, script.get("thumbnail_text") or script["hook"], fmt_name, cfg, out_dir / "thumbnail.jpg")
    meta = build_metadata(script, manifest, info)
    meta["checks"] = check_output(info, script, cfg)
    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    return meta


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("script_id")
    a = p.parse_args(argv)
    cfg = load_config()
    script = json.loads((ROOT / cfg["paths"]["scripts_dir"] / f"{a.script_id}.json").read_text())
    work = ROOT / cfg["paths"]["work_dir"] / a.script_id
    mpath = work / "media.json"
    if not mpath.exists():
        print(f"No media yet: run python -m pipeline.media {a.script_id}")
        return 1
    manifest = json.loads(mpath.read_text())
    t0 = time.time()
    print(f"Building {a.script_id} ({script['format']})")
    meta = build(cfg, script, manifest, work / "render")
    print(f"\nvideo:     {(work / 'render/video.mp4').relative_to(ROOT)}  "
          f"{meta['resolution'][0]}x{meta['resolution'][1]}, {meta['duration']}s")
    print(f"thumbnail: {(work / 'render/thumbnail.jpg').relative_to(ROOT)}")
    print(f"music:     {meta['music']['file'] if meta['music'] else 'NONE (silent track)'}")
    print(f"AI disclosure: {'ON' if meta['contains_synthetic_media'] else 'off'}")
    for c in meta["checks"]:
        print(f"CHECK FAILED: {c}")
    print(f"built in {time.time() - t0:.0f}s")
    return 1 if meta["checks"] else 0


if __name__ == "__main__":
    sys.exit(main())
