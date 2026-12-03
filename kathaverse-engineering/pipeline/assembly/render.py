"""Render one silent MP4 segment per section, with its text layers faded in line by line."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-an"]


def _run(cmd: list[str], stdin=None) -> None:
    p = subprocess.run(cmd, input=stdin, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {p.stderr.decode(errors='ignore')[-800:]}")


def overlay_args(layers: list[tuple[Path, float]], first_input: int, base_label: str):
    """Inputs + filter chain that fades each PNG layer in at its start time."""
    inputs, chain, cur = [], [], base_label
    for i, (png, start) in enumerate(layers):
        idx = first_input + i
        inputs += ["-loop", "1", "-i", str(png)]
        chain.append(f"[{idx}:v]format=rgba,fade=t=in:st={start:.2f}:d=0.35:alpha=1[t{i}]")
        chain.append(f"[{cur}][t{i}]overlay=0:0:shortest=1[o{i}]")
        cur = f"o{i}"
    return inputs, chain, cur


def plan_speed(clip_dur: float, need: float) -> tuple[str, float]:
    """('trim', start) | ('slow', factor) | ('loop', 0)."""
    if clip_dur <= 0:
        return "loop", 0.0
    if clip_dur >= need:
        spare = clip_dur - need
        return "trim", round(min(1.0, spare / 2), 2)   # skip a little of the (often shaky) start
    if clip_dur >= need * 0.6:
        return "slow", round(need / clip_dur, 4)
    return "loop", 0.0


def render_video(src: Path, clip_dur: float, need: float, size, fps: int, layers, out: Path) -> Path:
    W, H = size
    mode, val = plan_speed(clip_dur, need)
    pre = ["-stream_loop", "-1"] if mode == "loop" else []
    ss = ["-ss", str(val)] if mode == "trim" and val else []
    speed = f"setpts={val}*PTS," if mode == "slow" else ""
    base = (f"[0:v]{speed}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={W}:{H},setsar=1,fps={fps},trim=duration={need},setpts=PTS-STARTPTS[base]")
    inputs, chain, last = overlay_args(layers, 1, "base")
    graph = ";".join([base] + chain + [f"[{last}]format=yuv420p[v]"])
    _run(["ffmpeg", "-y", "-v", "error", *pre, *ss, "-i", str(src), *inputs,
          "-filter_complex", graph, "-map", "[v]", "-t", f"{need}", "-r", str(fps), *ENC, str(out)])
    return out


PHOTO_CENTER_Y = 0.26   # fitted (letterboxed) photos sit high; text goes underneath
PHOTO_MAX_ZOOM = 1.06


def letterbox_bottom(clip: dict, size) -> int:
    """Lowest pixel row a fitted photo reaches at full zoom (text must start below it)."""
    W, H = size
    fit_w = int(W * 0.96) if W < H else int(W * 0.9)
    h = fit_w * clip["height"] / clip["width"] * PHOTO_MAX_ZOOM
    return int(H * PHOTO_CENTER_Y + h / 2)


def letterboxed(clip: dict, size) -> bool:
    """True when a photo's orientation differs from the frame, so it's fitted, not filled."""
    W, H = size
    return clip.get("kind") == "photo" and (clip["width"] >= clip["height"]) != (W >= H)


def _ease(t: float) -> float:
    return t * t * (3 - 2 * t)  # smoothstep


def photo_frames(img: Image.Image, size, n: int, zoom=(1.0, 1.10)):
    """Yield RGB frames with a smooth slow zoom (Ken Burns).

    Same orientation as the frame -> fill (cover) and zoom.
    Different orientation -> blurred cover background + whole photo fitted on top, zooming.
    """
    W, H = size
    img = ImageOps.exif_transpose(img).convert("RGB")
    same = (img.width >= img.height) == (W >= H)
    if same:
        # Source is zoom_max times the frame; crop shrinks from the whole source (z=1) to one frame (z=max).
        zmax = zoom[1]
        src = ImageOps.fit(img, (int(W * zmax), int(H * zmax)), Image.LANCZOS)
        for i in range(n):
            z = zoom[0] + (zmax - zoom[0]) * _ease(i / max(n - 1, 1))
            cw, ch = src.width / z, src.height / z
            cx, cy = src.width / 2, src.height / 2
            box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
            yield src.resize((W, H), Image.BICUBIC, box=box)
    else:
        bg = ImageOps.fit(img, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
        fit_w = int(W * 0.96) if W < H else int(W * 0.9)
        fit = ImageOps.contain(img, (fit_w * 2, H * 2), Image.LANCZOS)  # hi-res source for smooth zoom
        base_w = fit_w
        base_h = int(fit.height * base_w / fit.width)
        for i in range(n):
            z = 1.0 + (PHOTO_MAX_ZOOM - 1.0) * _ease(i / max(n - 1, 1))
            w, h = int(base_w * z), int(base_h * z)
            frame = bg.copy()
            fg = fit.resize((w, h), Image.BICUBIC)
            frame.paste(fg, ((W - w) // 2, int(H * PHOTO_CENTER_Y - h / 2)))
            yield frame


def render_photo(src: Path, need: float, size, fps: int, layers, out: Path) -> Path:
    W, H = size
    n = int(round(need * fps))
    inputs, chain, last = overlay_args(layers, 1, "0:v")
    graph = ";".join(chain + [f"[{last}]format=yuv420p[v]"]) if chain else "[0:v]format=yuv420p[v]"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-", *inputs, "-filter_complex", graph, "-map", "[v]",
           "-t", f"{need}", *ENC, str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for frame in photo_frames(Image.open(src), size, n):
            p.stdin.write(frame.tobytes())
        p.stdin.close()
    except BrokenPipeError:
        pass
    err = p.stderr.read().decode(errors="ignore")
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {err[-800:]}")
    return out


def concat(segments: list[Path], out: Path) -> Path:
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{s.resolve()}'\n" for s in segments))
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    return out


def probe(path: Path) -> dict:
    import json
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,r_frame_rate:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    d = json.loads(p.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    return {"duration": float(d["format"]["duration"]), "width": v.get("width"), "height": v.get("height"),
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}
