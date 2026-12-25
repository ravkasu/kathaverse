"""Episode thumbnail (1280x720 JPEG) from the episode's own art: background, characters, big text."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import cinematic
from .assets import Sprites, background
from .text import TextKit

TW, TH = 1280, 720


def make(ep: dict, manifest: dict, root: Path, out: Path) -> Path:
    spec = ep.get("thumbnail") or {}
    bg_id = spec.get("background", ep["scenes"][0]["background"])
    frame = background(manifest["backgrounds"][bg_id], root, TW, TH).convert("RGBA")
    mood = spec.get("mood", "lamp") if ep.get("look") == "cinematic" else None
    if mood:
        frame = cinematic.relight_background(frame, mood)
    if frame.size != (TW, TH):
        frame = frame.crop((0, 0, TW, TH))
    # soft vignette so characters and text pop
    shade = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(shade).ellipse([-200, -150, TW + 200, TH + 250], fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", (TW, TH), (10, 10, 40, 255))
    frame = Image.composite(frame, dark, shade)

    for c in spec.get("characters", []):
        # render each sprite straight at its thumbnail size (no blurry upscaling)
        base = manifest["characters"][c["id"]]["height"]
        sprites = Sprites(manifest, root, int(TH * c.get("height", 0.8) / base), mood)
        img = sprites.get(c["id"], c.get("eyes", "open"), c.get("mouth", "open"))
        if c.get("flip"):
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        x, y = int(c["x"] * TW - img.width / 2), int(c.get("bottom", 1.02) * TH - img.height)
        pad = 40                                   # room for the blur so the glow has no hard edge
        mask = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad), 0)
        mask.paste(img.getchannel("A"), (pad, pad))
        glow = Image.new("RGBA", mask.size, (255, 236, 170, 255))
        glow.putalpha(mask.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.8)))
        frame.paste(glow, (x - pad, y - pad), glow)
        frame.paste(img, (x, y), img)

    tk = TextKit(manifest["font"])
    text = spec.get("text") or ep.get("thumbnail_text", ep["title"][:20])
    big = tk.fit(text, 150, int(TW * 0.62), color=(255, 221, 64, 255), stroke=10, stroke_color=(30, 10, 0, 255))
    frame.alpha_composite(big, ((TW - big.width) // 2, int(TH * 0.05)))
    badge = tk.pill(tk.line(f"EP {ep.get('episode', 1)}", 40, weight="heavy"), 22, 8, fill=(215, 38, 61, 235))
    frame.alpha_composite(badge, (28, TH - badge.height - 28))
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.convert("RGB").save(out, "JPEG", quality=90)
    return out
