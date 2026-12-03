"""Vertical Shorts (1080x1920) cut from an episode's scenes.

Each scene is drawn at 16:9 without captions, then a 1080x1080 window follows whoever is
speaking (auto-reframe). Hook on top, big captions low on the picture, all inside the area
YouTube's buttons and title don't cover.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from .render import SceneRenderer, speaks
from .text import TextKit, chunk_words
from .timeline import subtitle_cues

SW, SH = 1080, 1920
VIDEO_Y = 500          # top of the 1080x1080 picture (hook above, YouTube's title/buttons below)
END_CARD = 3.0         # seconds of "full story" banner at the end
SMOOTH = 0.08          # reframe follow speed per frame


def crop_target(poses: list, lines: list[dict], t_abs: float, W: int) -> float:
    """x (px) the vertical window should centre on: the speaker, else everyone visible."""
    speaking = [p.x for c, p in poses if p.visible and any(
        ln["start"] <= t_abs < ln["end"] and speaks(c["id"], ln["speaker"]) for ln in lines)]
    xs = speaking or [p.x for c, p in poses if p.visible and 0 <= p.x <= W]
    return sum(xs) / len(xs) if xs else W / 2


def clamp_crop(cx: float, W: int, win: int) -> int:
    return int(min(max(cx - win / 2, 0), W - win))


def plan(short: dict, items: list[dict]) -> list[dict]:
    """Pieces of this Short: [{item, offset, t0, t1}] with t0/t1 in seconds inside the scene.
    A Short lists whole scenes ("from_scenes") or exact lines ("parts": [{"scene", "lines": [a, b]}])
    so it can be cut down to 25-35 s."""
    by_id = {it["scene"]["id"]: it for it in items}
    parts = short.get("parts") or [{"scene": s} for s in short.get("from_scenes", [])]
    missing = [p["scene"] for p in parts if p["scene"] not in by_id]
    if missing:
        raise ValueError(f"{short['id']}: unknown scenes {missing}")
    out, t = [], 0.0
    for p in parts:
        it = by_id[p["scene"]]
        t0, t1 = 0.0, it["duration"]
        if "lines" in p:
            a, b = p["lines"]
            if not (0 <= a <= b < len(it["lines"])):
                raise ValueError(f"{short['id']}: scene {p['scene']} has no lines {a}-{b}")
            t0 = max(0.0, it["lines"][a]["start"] - it["start"] - 0.35)
            t1 = min(it["duration"], it["lines"][b]["end"] - it["start"] + 0.6)
        out.append({"item": it, "offset": t, "t0": t0, "t1": t1})
        t += t1 - t0
    return out


def total(parts: list[dict]) -> float:
    return sum(p["t1"] - p["t0"] for p in parts)


def _shift(p: dict, t_abs: float) -> float:
    """Episode time -> time inside the Short."""
    return t_abs - p["item"]["start"] - p["t0"] + p["offset"]


def short_lines(parts: list[dict]) -> list[dict]:
    """Spoken lines inside each piece, re-timed to the Short."""
    out = []
    for p in parts:
        it = p["item"]
        for ln in it["lines"]:
            local = ln["start"] - it["start"]
            if p["t0"] - 0.01 <= local and ln["end"] - it["start"] <= p["t1"] + 0.01:
                out.append({**ln, "start": _shift(p, ln["start"]), "end": _shift(p, ln["end"])})
    return out


def short_sfx(parts: list[dict], cues: list[dict]) -> list[dict]:
    out = []
    for p in parts:
        sid = p["item"]["scene"]["id"]
        for c in cues:
            local = c["start"] - p["item"]["start"]
            if c.get("scene_id") == sid and p["t0"] <= local < p["t1"]:
                out.append({**c, "start": round(_shift(p, c["start"]), 3)})
    return out


class ShortComposer:
    def __init__(self, short: dict, manifest: dict, total: float):
        self.short, self.total = short, total
        self.text = TextKit(manifest["font"])
        bg = Image.new("RGBA", (SW, SH), (11, 13, 46, 255))
        d = ImageDraw.Draw(bg)
        for y in range(SH):                       # night-blue gradient like the channel art
            k = y / SH
            d.line([(0, y), (SW, y)], fill=(int(11 + 32 * k), int(13 + 34 * k), int(46 + 76 * k), 255))
        self.bg = bg
        words = short["hook"].split()
        half = (len(words) + 1) // 2
        rows = [" ".join(words[:half]), " ".join(words[half:])] if len(words) > 4 else [short["hook"]]
        self.hook = [self.text.fit(r, 84, SW - 100, color=(255, 211, 77, 255), stroke=4,
                                   stroke_color=(40, 20, 0, 255)) for r in rows if r]
        self.label = self.text.line("KATHAVERSE", 34, color=(255, 233, 201, 255), weight="bold")

    def compose(self, picture: Image.Image, t: float, cues: list[dict], on_screen: str | None) -> Image.Image:
        frame = self.bg.copy()
        frame.alpha_composite(self.label, ((SW - self.label.width) // 2, 196))
        y = 240
        for row in self.hook:
            frame.alpha_composite(row, ((SW - row.width) // 2, y))
            y += row.height + 4
        frame.alpha_composite(picture.convert("RGBA"), (0, VIDEO_Y))
        end = t > self.total - END_CARD
        if on_screen and not end:
            pill = self.text.pill(self.text.fit(on_screen, 50, SW - 160))
            frame.alpha_composite(pill, ((SW - pill.width) // 2, VIDEO_Y + 30))
        for cue in cues:
            if cue["start"] <= t < cue["end"]:
                for k, part in enumerate(chunk_words(cue["text"], 4)[:2]):
                    im = self.text.fit(part, 66, SW - 100, stroke=6)
                    frame.alpha_composite(im, ((SW - im.width) // 2, VIDEO_Y + 830 + k * 88))
        if end:
            card = self.text.pill(self.text.fit("👉 Full story on Kathaverse", 54, SW - 160),
                                  fill=(215, 38, 61, 230))
            frame.alpha_composite(card, ((SW - card.width) // 2, VIDEO_Y + 30))
        return frame.convert("RGB")


def encode_short(job: dict) -> str:
    """Render one Short (no audio) to job['out']."""
    manifest, root, fps = job["manifest"], Path(job["root"]), job["fps"]
    parts = job["parts"]
    lines = short_lines(parts)
    cues = subtitle_cues(lines, lambda s: chunk_words(s, 8))
    comp = ShortComposer(job["short"], manifest, total(parts))
    W, H = manifest["frame"]["width"], manifest["frame"]["height"]   # scene drawn at 16:9, 1080 high
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", job["out"]]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for p in parts:
            it = p["item"]
            r = SceneRenderer(it, manifest, root, W, H, fps, job["envelopes"])
            items = it["scene"].get("on_screen_text", [])
            cx = None
            for i in range(int(round((p["t1"] - p["t0"]) * fps))):
                t = p["t0"] + i / fps
                t_abs = it["start"] + t
                target = crop_target(r.poses(t, it["duration"]), it["lines"], t_abs, W)
                cx = target if cx is None else cx + (target - cx) * SMOOTH
                x0 = clamp_crop(cx, W, H)
                picture = r.frame(t, overlays=False).crop((x0, 0, x0 + H, H))
                if picture.size != (SW, SW):
                    picture = picture.resize((SW, SW), Image.BILINEAR)
                label = items[min(int(t // (it["duration"] / len(items))), len(items) - 1)] if items else None
                proc.stdin.write(comp.compose(picture, p["offset"] + t - p["t0"], cues, label).tobytes())
    finally:
        proc.stdin.close()
        err = proc.stderr.read()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"short encode failed: {err.decode(errors='ignore')[-600:]}")
    return job["out"]
