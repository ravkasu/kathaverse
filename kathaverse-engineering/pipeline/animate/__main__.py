"""python -m pipeline.animate channels/kathaverse/episodes/<id>.json [--scenes s01,s03] [--preview]

Writes work/<id>/render/video.mp4 and stops. You watch it before anything is uploaded.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import cinematic, fx, motion, render, review, sfx, shorts, thumbnail, timeline, voice

REPO = Path(__file__).resolve().parents[2]


def check(ep: dict, manifest: dict) -> list[str]:
    """Problems that would break a render, found before any slow work starts."""
    errs = []
    voices = ep.get("voices", {})
    if ep.get("look") not in (None, "cinematic"):
        errs.append(f"unknown look {ep['look']}")
    for sc in ep["scenes"]:
        sid = sc["id"]
        if sc["background"] not in manifest["backgrounds"]:
            errs.append(f"{sid}: unknown background {sc['background']}")
        if sc.get("camera_motion", "static") not in motion.CAMERAS:
            errs.append(f"{sid}: unknown camera {sc.get('camera_motion')}")
        if sc.get("light") and sc["light"] not in fx.LIGHTS:
            errs.append(f"{sid}: unknown light {sc['light']}")
        if sc.get("particles") and sc["particles"] not in fx.PARTICLES:
            errs.append(f"{sid}: unknown particles {sc['particles']}")
        if sc.get("mood", "lamp") not in cinematic.MOODS:
            errs.append(f"{sid}: unknown mood {sc['mood']}")
        ids = {c["id"] for c in sc.get("characters", [])}
        for s in sc.get("shots", []):
            if s.get("on") and s["on"] not in ids:
                errs.append(f"{sid}: shot on {s['on']}, who is not in the scene")
        for c in sc.get("characters", []):
            if c["id"] not in manifest["characters"]:
                errs.append(f"{sid}: unknown character {c['id']}")
            if c.get("motion", "idle") not in motion.MOTIONS:
                errs.append(f"{sid}: unknown motion {c.get('motion')} for {c['id']}")
            if "attach" in c and c["attach"]["to"] not in ids:
                errs.append(f"{sid}: {c['id']} attached to missing {c['attach']['to']}")
        for ln in timeline.scene_lines(sc):
            if ln["speaker"] not in voices:
                errs.append(f"{sid}: no voice for speaker {ln['speaker']}")
    n_lines = {sc["id"]: len(timeline.scene_lines(sc)) for sc in ep["scenes"]}
    for sh in ep.get("shorts", []):
        for part in sh.get("parts") or [{"scene": x} for x in sh.get("from_scenes", [])]:
            if part["scene"] not in n_lines:
                errs.append(f"short {sh['id']}: unknown scene {part['scene']}")
            elif "lines" in part:
                a, b = part["lines"]
                if not 0 <= a <= b < n_lines[part["scene"]]:
                    errs.append(f"short {sh['id']}: scene {part['scene']} has no lines {a}-{b}")
    return errs


def mix_look(ep: dict) -> dict:
    """Cinematic episodes: a fuller score and a little temple echo on the voices."""
    return {"music_volume": 0.42, "echo": True} if ep.get("look") == "cinematic" else {}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pipeline.animate")
    ap.add_argument("episode")
    ap.add_argument("--scenes", help="comma-separated scene ids (prefix match) for a quick test")
    ap.add_argument("--preview", action="store_true", help="half size, 12 fps: fast check")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--shorts", action="store_true", help="also render the episode's Shorts")
    ap.add_argument("--no-episode", action="store_true", help="skip the long video (e.g. only Shorts)")
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "submit":
        return submit_cmd(argv[1:])
    a = ap.parse_args(argv)

    ep_path = Path(a.episode).resolve()
    root = ep_path.parent.parent
    ep = json.loads(ep_path.read_text())
    manifest = json.loads((root / "manifest.json").read_text())
    errs = check(ep, manifest)
    if errs:
        print("Episode has problems:\n  " + "\n  ".join(errs))
        return 1

    W, H, fps = manifest["frame"]["width"], manifest["frame"]["height"], manifest["frame"]["fps"]
    if a.preview:
        W, H, fps = W // 2, H // 2, 12
    scenes = [{**s, "look": ep.get("look")} for s in ep["scenes"]]
    if a.scenes:
        wanted = a.scenes.split(",")
        scenes = [s for s in scenes if any(s["id"].startswith(w) for w in wanted)]

    work = REPO / "work" / ep["id"]
    (work / "render").mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    jobs = [{"scene": s["id"], "index": i, **ln} for s in scenes for i, ln in enumerate(timeline.scene_lines(s))]
    print(f"Voices: {len(jobs)} lines (edge-tts)")
    audio = voice.synthesize(jobs, ep["voices"], work / "voice")
    items = timeline.build(scenes, {k: v["duration"] for k, v in audio.items()})
    all_lines, envelopes = [], {}
    for it in items:
        for ln in it["lines"]:
            key = (it["scene"]["id"], ln["index"])
            ln.update(scene_id=key[0], path=audio[key]["path"])
            envelopes[key] = voice.envelope(audio[key]["path"], fps)
            all_lines.append(ln)
    total = sum(it["duration"] for it in items)
    fx = sfx.cues(items, REPO / "assets" / "sfx")
    print(f"Timeline: {len(items)} scenes, {total:.1f} s, {len(fx)} sound effects")

    music = None
    if ep.get("music_file"):
        m = REPO / manifest.get("music_dir", "assets/music") / ep["music_file"]
        music = str(m) if m.exists() else None
        if not music:
            print(f"Music file missing, rendering without music: {m}")

    if a.shorts:
        if a.scenes or a.preview:
            print("Shorts need the full episode timeline at full size: run without --scenes/--preview")
            return 1
        render_shorts(ep, manifest, root, items, envelopes, music, work, fps, a.workers, fx)
    if a.no_episode:
        print("Stopped here for your review. Nothing has been uploaded.")
        return 0

    suffix = "-preview" if a.preview else ""
    scene_jobs = []
    for it in items:
        env = {k: v for k, v in envelopes.items() if k[0] == it["scene"]["id"]}
        scene_jobs.append({"item": it, "manifest": manifest, "root": str(root), "W": W, "H": H, "fps": fps,
                           "envelopes": env, "out": str(work / "render" / f"{it['scene']['id']}{suffix}.mp4")})
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        parts = []
        for out in pool.map(render.encode_scene, scene_jobs):
            parts.append(out)
            print(f"  rendered {Path(out).name}  ({time.time() - t0:.0f} s)")
    silent = render.concat(parts, work / "render" / f"video-silent{suffix}.mp4")
    if not a.preview and not a.scenes:
        thumbnail.make(ep, manifest, root, work / "render" / "thumbnail.jpg")
    mix = work / "render" / f"audio{suffix}.m4a"
    p = subprocess.run(render.mix_args(total, music, all_lines, str(mix), sfx=fx, music_fade_in=float(ep.get("music_fade_in", 1.5)), **mix_look(ep)), capture_output=True)
    if p.returncode != 0:
        print(p.stderr.decode(errors="ignore")[-800:])
        return 1
    final = render.mux(silent, mix, work / "render" / f"video{suffix}.mp4")
    (work / "render" / "timeline.json").write_text(json.dumps(
        [{"scene": it["scene"]["id"], "start": it["start"], "duration": it["duration"]} for it in items], indent=2))
    print(f"Done in {time.time() - t0:.0f} s: {final}")
    print("Stopped here for your review. Nothing has been uploaded.")
    return 0


def render_shorts(ep, manifest, root, items, envelopes, music, work, fps, workers, fx=None) -> list[Path]:
    out_dir = work / "shorts"
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs, metas = [], []
    for s in ep.get("shorts", []):
        parts = shorts.plan(s, items)
        ids = {p["item"]["scene"]["id"] for p in parts}
        jobs.append({"short": s, "parts": parts, "manifest": manifest, "root": str(root), "fps": fps,
                     "envelopes": {k: v for k, v in envelopes.items() if k[0] in ids},
                     "out": str(out_dir / f"{s['id']}-silent.mp4")})
        metas.append((s, parts))
    done = []
    with ProcessPoolExecutor(max_workers=max(1, min(workers, len(jobs) or 1))) as pool:
        for (s, parts), silent in zip(metas, pool.map(shorts.encode_short, jobs)):
            total = shorts.total(parts)
            mix = out_dir / f"{s['id']}.m4a"
            hit = [] if ep.get("look") == "cinematic" else [{"path": str(sfx.render("thump", REPO / "assets" / "sfx")), "start": 0.0}]   # hook hit at frame 0
            p = subprocess.run(render.mix_args(total, music, shorts.short_lines(parts), str(mix),
                                               sfx=hit + shorts.short_sfx(parts, fx or []),
                                               music_fade_in=0, music_fade_out=0.6, **mix_look(ep)), capture_output=True)
            if p.returncode != 0:
                raise RuntimeError(p.stderr.decode(errors="ignore")[-800:])
            final = render.mux(Path(silent), mix, out_dir / f"{s['id']}.mp4")
            print(f"  Short {s['id']}: {total:.0f} s -> {final}")
            done.append(final)
    return done


def submit_cmd(argv) -> int:
    ap = argparse.ArgumentParser(prog="python -m pipeline.animate submit")
    ap.add_argument("episode")
    a = ap.parse_args(argv)
    ep_path = Path(a.episode).resolve()
    root = ep_path.parent.parent
    ep = json.loads(ep_path.read_text())
    manifest = json.loads((root / "manifest.json").read_text())
    results = review.submit(ep, root, REPO / "work" / ep["id"], manifest.get("hashtags_first"))
    for vid, dest, problems in results:
        state = "in review" if dest else "skipped"
        print(f"  {vid}: {state}" + (f"  PROBLEMS: {'; '.join(problems)}" if problems else ""))
    print(f"Review page: {root / 'review' / 'index.html'}")
    print("Stopped here. Approve by moving a folder from review/ to approved/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
