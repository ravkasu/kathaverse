"""Vertical Shorts (1080x1920) cut from an episode's scenes.

Layout "fullbleed" (from 20 Dec 2026). Analytics showed 70% of viewers swiping away at once
from the old layout (a static title card over a small square picture), so now:
- the scene is drawn 1920 px tall and a 1080x1920 window follows whoever is speaking
  (auto-reframe), filling the whole screen;
- the very first frame is already moving: a quick punch-in zoom, a hit sound and the hook
  question in big letters, which fades out after a couple of seconds;
- no channel label, no 3-second end card: a small "Full story" pill only in the last moment,
  so the Short loops cleanly;
- big 3-word captions sit above YouTube's title and buttons.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from .render import SceneRenderer, speaks
from .text import TextKit, chunk_quiet, chunk_words
from .timeline import subtitle_cues

SW, SH = 1080, 1920
LAYOUT = "fullbleed"   # written into each Short's metadata so old-layout Shorts can be told apart
HOOK_SECS = 2.6        # hook question on screen for the first seconds
PUNCH_SECS = 0.9       # punch-in zoom at the very start (movement in the first second)
PUNCH_ZOOM = 0.16
END_PILL = 1.6         # "Full story" pill in the last moment only
SMOOTH = 0.10          # reframe follow speed per frame
CAPTION_Y = 1180       # above YouTube's title/description overlay
HOOK_Y = 250


def crop_target(poses: list, lines: list[dict], t_abs: float, W: int, win: int | None = None,
                near: float | None = None, focus: dict | None = None) -> float:
    """x (px) the vertical window should centre on: the speaker, else everyone visible.
    When a narrator (or someone off screen) talks and the visible characters are too far apart to fit
    in the window (win), stay with the one closest to `near` instead of showing the gap between them.
    focus: {character id: px to shift by}, for wide lying figures whose face is not in the middle."""
    focus = focus or {}
    at = [(c, p, p.x + focus.get(c["id"], 0)) for c, p in poses if p.visible]
    speaking = [x for c, _, x in at if any(
        ln["start"] <= t_abs < ln["end"] and speaks(c["id"], ln["speaker"]) for ln in lines)]
    xs = speaking or [x for _, p, x in at if 0 <= p.x <= W]
    if not xs:
        return W / 2
    if win and max(xs) - min(xs) > win * 0.6:
        return min(xs, key=lambda x: abs(x - (W / 2 if near is None else near)))
    return sum(xs) / len(xs)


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


def hook_rows(hook: str, max_words: int = 3) -> list[str]:
    """Split the hook into short, balanced rows (3 words or fewer each)."""
    words = hook.split()
    n = max(1, -(-len(words) // max_words))
    per = -(-len(words) // n)
    return [" ".join(words[i:i + per]) for i in range(0, len(words), per)]


def punch(t: float) -> float:
    """Zoom factor for the opening punch-in: 1+PUNCH_ZOOM at t=0 easing to 1.0."""
    if t >= PUNCH_SECS:
        return 1.0
    u = t / PUNCH_SECS
    return 1.0 + PUNCH_ZOOM * (1 - u) ** 3


def episode_no(short_id: str) -> int | None:
    m = re.match(r"ep(\d+)", short_id)
    return int(m.group(1)) if m else None


class ShortComposer:
    def __init__(self, short: dict, manifest: dict, total: float):
        self.short, self.total = short, total
        self.text = TextKit(manifest["font"])
        self.hook = [self.text.fit(r, 104, SW - 90, color=(255, 214, 64, 255), stroke=9,
                                   stroke_color=(25, 10, 0, 255)) for r in hook_rows(short["hook"])]
        shade = Image.new("L", (1, 760))
        for y in range(760):
            shade.putpixel((0, y), int(150 * (1 - y / 760) ** 1.5))
        self.shade = Image.new("RGBA", (SW, 760), (0, 0, 0, 0))
        self.shade.putalpha(shade.resize((SW, 760)))
        n = episode_no(short["id"])
        self.end = self.text.pill(self.text.fit(f"▶ Full story: Episode {n}" if n else "▶ Full story on Kathaverse",
                                                50, SW - 200), fill=(215, 38, 61, 235))
        self._cap = {}
        self.quiet = False
        self.names = frozenset()

    def caption(self, text: str) -> Image.Image:
        if text not in self._cap:
            self._cap[text] = self.text.fit(text, 82, SW - 240, stroke=8)
        return self._cap[text]

    def compose(self, picture: Image.Image, t: float, cues: list[dict], on_screen: str | None) -> Image.Image:
        frame = picture.convert("RGBA")
        if self.quiet and t < HOOK_SECS:               # cinematic: the story opens cold, no big hook letters
            pass
        elif t < HOOK_SECS:
            a = 1.0 if t < HOOK_SECS - 0.35 else (HOOK_SECS - t) / 0.35
            pop = 1.0 + 0.10 * max(0.0, 1 - t / 0.18)            # tiny pop on the first frames
            layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            layer.alpha_composite(self.shade, (0, 0))
            y = HOOK_Y
            for row in self.hook:
                im = row if pop == 1.0 else row.resize((int(row.width * pop), int(row.height * pop)))
                layer.alpha_composite(im, ((SW - im.width) // 2, y))
                y += int(row.height * 0.92)
            if a < 1:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
            frame.alpha_composite(layer)
        elif t > self.total - END_PILL:
            end = self.text.quiet("full story on Kathaverse", 46, SW - 200, frozenset(["Kathaverse"])) if self.quiet else self.end
            frame.alpha_composite(end, ((SW - end.width) // 2, 1400 if self.quiet else HOOK_Y))
        elif on_screen:
            pill = self.text.pill(self.text.fit(on_screen, 52, SW - 180))
            frame.alpha_composite(pill, ((SW - pill.width) // 2, HOOK_Y))
        for cue in cues:
            if cue["start"] <= t < cue["end"]:
                im = self.text.quiet(cue["text"], 62, SW - 260, self.names) if self.quiet else self.caption(cue["text"])
                frame.alpha_composite(im, ((SW - im.width) // 2, CAPTION_Y))
                break
        return frame.convert("RGB")


def encode_short(job: dict) -> str:
    """Render one Short (no audio) to job['out']."""
    manifest, root, fps = job["manifest"], Path(job["root"]), job["fps"]
    parts = job["parts"]
    lines = short_lines(parts)
    cine = parts[0]["item"]["scene"].get("look") == "cinematic"
    cues = subtitle_cues(lines, chunk_quiet if cine else lambda s: chunk_words(s, 3))
    comp = ShortComposer(job["short"], manifest, total(parts))
    W0, H0 = manifest["frame"]["width"], manifest["frame"]["height"]
    H = SH                                  # draw the 16:9 scene 1920 px tall, then cut a 1080-wide window
    W = round(W0 * H / H0)
    win = SW
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", job["out"]]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for p in parts:
            it = p["item"]
            r = SceneRenderer(it, manifest, root, W, H, fps, job["envelopes"], near=False)
            cine = r.cine
            if cine:
                comp.quiet, comp.names = True, r.names
            items = it["scene"].get("on_screen_text", [])
            focus = {cid: spec["focus_dx"] * H for cid, spec in manifest["characters"].items() if "focus_dx" in spec}
            cx = None
            for i in range(int(round((p["t1"] - p["t0"]) * fps))):
                t = p["t0"] + i / fps
                ts = p["offset"] + t - p["t0"]                # time inside the Short
                t_abs = it["start"] + t
                if cx is None:                                # start already framed on the first speaker
                    first = next((ln["start"] for ln in it["lines"] if ln["start"] >= t_abs - 0.01), t_abs)
                    look = first - it["start"] + 0.05
                    cx = crop_target(r.poses(look, it["duration"]), it["lines"], it["start"] + look, W, win, focus=focus)
                target = crop_target(r.poses(t, it["duration"]), it["lines"], t_abs, W, win, cx, focus)
                cx = cx + (target - cx) * SMOOTH
                x0 = clamp_crop(cx, W, win)
                if cine:                                      # the scene's own cuts, framed for a phone
                    z, fx_, fy, _ = r.cine_view(t, it["duration"])
                    on = z > 1.45
                    view = (max(1.0, z * .72) * punch(ts), fx_ if on else x0 + win / 2, fy if on else H / 2)
                    picture = r.cine_picture(t, view, (SW, SH), on)
                    proc.stdin.write(comp.compose(picture, ts, cues, None).tobytes())
                    continue
                full = r.frame(t, overlays=False, fade=False)   # hard cuts, never a black first frame
                z = punch(ts)
                if z > 1.0:                                   # punch-in around the window's centre
                    w, h = win / z, H / z
                    xc = x0 + win / 2
                    picture = full.resize((SW, SH), Image.BILINEAR,
                                          box=(xc - w / 2, (H - h) / 2, xc + w / 2, (H + h) / 2))
                else:
                    picture = full.crop((x0, 0, x0 + win, H))
                label = items[min(int(t // (it["duration"] / len(items))), len(items) - 1)] if items else None
                proc.stdin.write(comp.compose(picture, ts, cues, label).tobytes())
    finally:
        proc.stdin.close()
        err = proc.stderr.read()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"short encode failed: {err.decode(errors='ignore')[-600:]}")
    return job["out"]
