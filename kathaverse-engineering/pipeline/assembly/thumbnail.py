"""Thumbnail with Pillow: best real visual + darkening gradient + 2-3 big words.

Long videos: 1280x720 JPEG under 2 MB (YouTube's limit). Shorts can't get a custom thumbnail
through the API, so for Shorts we make a 1080x1920 cover for review only.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from .text import Style, fit_line, safe_box

MAX_BYTES = 2 * 1024 * 1024


def pick_visual(manifest: dict) -> dict | None:
    secs = [s["clip"] for s in manifest["sections"] if s["clip"] and s["clip"].get("path")]
    for pref in ("real-photo", "specific"):
        for c in secs:
            if c["match"] == pref:
                return c
    return secs[0] if secs else None


def _image_for(clip: dict) -> Image.Image:
    if clip["kind"] == "photo":
        return Image.open(clip["path"])
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "f.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", clip["path"], "-frames:v", "1", str(f)], check=True)
        return Image.open(f).copy()


def make(manifest: dict, text: str, fmt_name: str, cfg: dict, out: Path) -> Path:
    size = (1280, 720) if fmt_name == "long" else (1080, 1920)
    W, H = size
    clip = pick_visual(manifest)
    base = ImageOps.fit(ImageOps.exif_transpose(_image_for(clip)).convert("RGB"), size, Image.LANCZOS) if clip \
        else Image.new("RGB", size, (25, 25, 35))
    # Bottom-to-top darkening so the words pop on any photo.
    grad = Image.new("L", (1, H))
    for y in range(H):
        grad.putpixel((0, y), int(200 * max(0.0, (y / H - 0.35) / 0.65)))
    base = Image.composite(Image.new("RGB", size, (0, 0, 0)), base, grad.resize(size)).convert("RGBA")
    style = Style.from_config(cfg)
    x0, y0, x1, y1 = safe_box(fmt_name, size, cfg)
    words = text.upper().split()
    lines = [" ".join(words[: (len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])] if len(words) > 3 else [text.upper()]
    size_px = int(H * (0.16 if fmt_name == "long" else 0.075))
    imgs = [fit_line(l, style, size_px, "heavy", (x1 - x0), stroke=max(3, size_px // 22),
                     color=(255, 214, 64, 255) if i == 0 else (255, 255, 255, 255)) for i, l in enumerate(lines) if l]
    total = sum(i.height for i in imgs)
    y = (y1 - total - int(H * 0.02)) if fmt_name == "long" else int(H * 0.60 - total / 2)
    for im in imgs:
        base.alpha_composite(im, ((W - im.width) // 2, y))
        y += im.height
    rgb = base.convert("RGB")
    for q in (92, 85, 75, 65):
        rgb.save(out, "JPEG", quality=q, optimize=True)
        if out.stat().st_size <= MAX_BYTES:
            break
    return out
