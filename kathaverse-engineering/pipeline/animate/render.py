"""Draw frames, encode scenes in parallel, mix the soundtrack, mux the episode."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image

from . import motion
from .assets import Sprites, background
from .fx import FX
from .text import TextKit, chunk_words
from .timeline import subtitle_cues

FADE_IN = 0.25          # each scene fades up from black
MOUTH_OPEN = 0.3        # envelope level that opens the mouth


def speaks(cid: str, speaker: str) -> bool:
    return speaker != "narrator" and (cid == speaker or cid.startswith(speaker + "-"))


def mouth_state(cid: str, t_abs: float, lines: list[dict], envelopes: dict, fps: int) -> str:
    for ln in lines:
        if ln["start"] <= t_abs < ln["end"] and speaks(cid, ln["speaker"]):
            env = envelopes.get((ln["scene_id"], ln["index"]), [])
            i = int((t_abs - ln["start"]) * fps)
            return "open" if i < len(env) and env[i] > MOUTH_OPEN else "closed"
    return "closed"


class SceneRenderer:
    def __init__(self, item: dict, manifest: dict, root: Path, W: int, H: int, fps: int, envelopes: dict):
        self.item, self.sc = item, item["scene"]
        self.manifest, self.W, self.H, self.fps = manifest, W, H, fps
        self.envelopes = envelopes
        self.bg_spec = manifest["backgrounds"][self.sc["background"]]
        self.bg = background(self.bg_spec, root, W, H)
        self.sprites = Sprites(manifest, root, H)
        self.text = TextKit(manifest["font"])
        self.cues = subtitle_cues(item["lines"], chunk_words)
        self.seeds = {c["id"]: i + 1 for i, c in enumerate(self.sc.get("characters", []))}
        self.fx = FX(self.sc, W, H)

    # --- layers -------------------------------------------------------------------------
    def bg_frame(self, t: float, dur: float) -> Image.Image:
        W, H = self.W, self.H
        if self.bg_spec.get("spin"):
            side = self.bg.width
            rot = self.bg.rotate(-t * 25, resample=Image.BILINEAR)
            off = ((side - W) // 2, (side - H) // 2)
            return rot.crop((off[0], off[1], off[0] + W, off[1] + H))
        if self.bg_spec.get("scroll"):
            span = self.bg.width - W
            x = int(span * motion.ease_in_out(t / max(dur, 0.1)))
            return self.bg.crop((x, 0, x + W, H))
        return self.bg.copy()

    def poses(self, t: float, dur: float) -> list[tuple[dict, motion.Pose]]:
        ground = self.bg_spec["ground"]
        chars = self.sc.get("characters", [])
        placed = {}
        for c in chars:
            if "attach" not in c:
                placed[c["id"]] = motion.pose(c, t, dur, self.W, self.H, ground, self.seeds[c["id"]])
        for c in chars:
            if "attach" in c:
                a = c["attach"]
                host = placed[a["to"]]
                own = motion.pose({**c, "x": 0, "y": 0}, t, dur, self.W, self.H, ground, self.seeds[c["id"]])
                own.x = host.x + a.get("dx", 0) * self.H
                own.y += host.y + a.get("dy", 0) * self.H
                own.z = host.z + 0.01
                own.visible = own.visible and host.visible
                own.alpha *= host.alpha
                placed[c["id"]] = own
        return sorted(((c, placed[c["id"]]) for c in chars), key=lambda cp: cp[1].z)

    def draw_char(self, frame: Image.Image, c: dict, p: motion.Pose, t_abs: float, t: float):
        if not p.visible or p.alpha <= 0.01:
            return
        cid = c["id"]
        eyes = "closed" if c.get("eyes") == "closed" or motion.blinking(t, self.seeds[cid]) else "open"
        img = self.sprites.get(cid, eyes, mouth_state(cid, t_abs, self.item["lines"], self.envelopes, self.fps))
        aura = None
        if c.get("glow"):
            aura, pad = self.fx.glow(self.sprites.get(cid), c["glow"], t)
        if abs(p.scale - 1) > 0.002:
            img = img.resize((max(1, int(img.width * p.scale)), max(1, int(img.height * p.scale))), Image.BILINEAR)
            if aura is not None:
                aura = aura.resize((max(1, int(aura.width * p.scale)), max(1, int(aura.height * p.scale))),
                                   Image.BILINEAR)
        prop = self.manifest["characters"][cid]["kind"] == "prop"
        if abs(p.rot) > 0.05:
            w0, h0 = img.size
            img = img.rotate(p.rot, resample=Image.BICUBIC, expand=True)
            # keep the anchor (bottom-centre) where it was
            cx, cy = p.x, (p.y if prop else p.y - h0 / 2)
            x, y = int(cx - img.width / 2), int(cy - img.height / 2)
        else:
            x = int(p.x - img.width / 2)
            y = int(p.y - img.height / 2) if prop else int(p.y - img.height)
        if p.alpha < 0.999:
            a = img.getchannel("A").point(lambda v: int(v * p.alpha))
            img = img.copy()
            img.putalpha(a)
            if aura is not None:
                aura.putalpha(aura.getchannel("A").point(lambda v: int(v * p.alpha)))
        if aura is not None:   # centred on the sprite, drawn behind it
            gx = x + img.width // 2 - aura.width // 2
            gy = y + img.height // 2 - aura.height // 2
            frame.paste(aura, (gx, gy), aura) if gx < 0 or gy < 0 else frame.alpha_composite(aura, (gx, gy))
        frame.alpha_composite(img, dest=(x, y)) if 0 <= x and 0 <= y and x + img.width <= frame.width \
            and y + img.height <= frame.height else frame.paste(img, (x, y), img)

    def overlays(self, frame: Image.Image, t: float, t_abs: float, dur: float):
        W, H = self.W, self.H
        k_ = H / 1080                                     # text sizes are designed for 1080p
        items = self.sc.get("on_screen_text", [])
        if items and self.bg_spec.get("title"):
            title = self.text.fit(items[0], int(150 * k_), int(W * 0.8), color=(255, 211, 77, 255), stroke=max(1, int(3 * k_)),
                                  stroke_color=(60, 30, 0, 255))
            frame.alpha_composite(title, ((W - title.width) // 2, int(H * 0.50)))
            for k, extra in enumerate(items[1:]):
                im = self.text.fit(extra, int(60 * k_), int(W * 0.8), weight="bold", stroke=max(1, int(2 * k_)))
                frame.alpha_composite(im, ((W - im.width) // 2, int(H * (0.67 + 0.08 * k))))
        elif items:
            slot = dur / len(items)
            k = min(int(t // slot), len(items) - 1)
            local = t - k * slot
            if local > 0.3:
                im = self.text.pill(self.text.fit(items[k], int(58 * k_), int(W * 0.8)), int(30 * k_), int(14 * k_))
                frame.alpha_composite(im, ((W - im.width) // 2, int(H * 0.06)))
        for cue in self.cues:
            if cue["start"] <= t_abs < cue["end"]:
                im = self.text.fit(cue["text"], int(50 * k_), int(W * 0.86), weight="bold", stroke=max(1, int(4 * k_)),
                                   color=(255, 245, 210, 255) if cue["speaker"] == "narrator" else (255, 255, 255, 255))
                frame.alpha_composite(im, ((W - im.width) // 2, int(H * 0.86)))

    def frame(self, t: float, overlays: bool = True, fade: bool = True) -> Image.Image:
        dur, t_abs = self.item["duration"], self.item["start"] + t
        frame = self.bg_frame(t, dur).convert("RGBA")
        for c, p in self.poses(t, dur):
            self.draw_char(frame, c, p, t_abs, t)
        frame = self.fx.after_characters(frame, t)
        zoom, cx, cy = motion.camera(self.sc.get("camera_motion", "static"), t, dur, self.sc.get("camera_target"))
        if zoom > 1.001 or abs(cx - 0.5) > 0.001:
            w, h = self.W / zoom, self.H / zoom
            x0 = min(max(cx * self.W - w / 2, 0), self.W - w)
            y0 = min(max(cy * self.H - h / 2, 0), self.H - h)
            frame = frame.resize((self.W, self.H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
        if overlays:
            self.overlays(frame, t, t_abs, dur)
        if fade and t < FADE_IN:
            frame = Image.blend(Image.new("RGBA", frame.size, (0, 0, 0, 255)), frame, t / FADE_IN)
        return frame.convert("RGB")


def encode_scene(job: dict) -> str:
    """Worker: render one scene to its own mp4 (no audio)."""
    r = SceneRenderer(job["item"], job["manifest"], Path(job["root"]), job["W"], job["H"], job["fps"],
                      job["envelopes"])
    n = int(round(job["item"]["duration"] * job["fps"]))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{job['W']}x{job['H']}",
           "-r", str(job["fps"]), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", job["out"]]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i in range(n):
            proc.stdin.write(r.frame(i / job["fps"]).tobytes())
    finally:
        proc.stdin.close()
        err = proc.stderr.read()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"encode failed for {job['out']}: {err.decode(errors='ignore')[-600:]}")
    return job["out"]


def concat(parts: list[str], out: Path) -> Path:
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{Path(p).resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(out)], check=True)
    return out


def mix_args(total: float, music: str | None, lines: list[dict], out: str, music_volume: float = 0.22,
             sfx: list[dict] | None = None, sfx_volume: float = 0.55, music_fade_in: float = 1.5,
             music_fade_out: float = 3.0) -> list[str]:
    """Voices placed at their times, music looped underneath and ducked while anyone speaks,
    sound effects on top."""
    inputs, graph = [], []
    sfx = sfx or []
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        graph.append(f"[0:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={music_volume},"
                     + (f"afade=t=in:d={music_fade_in}," if music_fade_in > 0 else "") +
                     f"afade=t=out:st={max(total - music_fade_out, 0):.2f}:d={music_fade_out}[mus]")
    labels = []
    for i, ln in enumerate(lines):
        idx = (1 if music else 0) + i
        inputs += ["-i", ln["path"]]
        ms = int(ln["start"] * 1000)
        graph.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
        labels.append(f"[v{i}]")
    if labels:
        graph.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total:.3f}[voice]")
        if music:
            graph += ["[voice]asplit=2[vk][vm]",
                      "[mus][vk]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=400[duck]",
                      "[duck][vm]amix=inputs=2:normalize=0[mix]"]
        else:
            graph.append("[voice]anull[mix]")
    elif music:
        graph.append("[mus]anull[mix]")
    elif not sfx:
        return ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", f"{total:.3f}", "-c:a", "aac", out]
    else:
        graph.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total:.3f}[mix]")
    if sfx:
        base = (1 if music else 0) + len(lines)
        fx = []
        for j, e in enumerate(sfx):
            inputs += ["-i", e["path"]]
            ms = int(e["start"] * 1000)
            graph.append(f"[{base + j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={sfx_volume},"
                         f"adelay={ms}|{ms}[f{j}]")
            fx.append(f"[f{j}]")
        graph.append(f"[mix]{''.join(fx)}amix=inputs={len(fx) + 1}:normalize=0[mixfx]")
        graph.append(f"[mixfx]atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    else:
        graph.append(f"[mix]atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    return ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
            "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", out]


def mux(video: Path, audio: Path, out: Path) -> Path:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return out
