"""Render on-screen text as transparent PNGs with Pillow (this FFmpeg build has no drawtext).

Handles colour emoji (Apple Color Emoji only renders at 160 px, so emoji are drawn at that
size and scaled), auto-shrinks lines that don't fit, and keeps text inside the safe zone.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Emoji sequences: pictographs (+ optional VS16 / ZWJ chains), flags (regional-indicator pairs), keycaps.
EMOJI = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})"
    "|(?:[\U0001F000-\U0001FAFF☀-➿⬀-⯿⌀-⏿][️‍"
    "\U0001F3FB-\U0001F3FF]*(?:‍[\U0001F000-\U0001FAFF☀-➿][️]?)*)"
)
EMOJI_PX = 160


@dataclass
class Style:
    font: str
    index: dict
    emoji_font: str | None
    fallback_font: str | None = None

    @classmethod
    def from_config(cls, cfg: dict) -> "Style":
        t = cfg["style"]["text"]
        emoji = t.get("emoji_font")
        return cls(t["font"], t["font_index"], emoji if emoji and Path(emoji).exists() else None,
                   t.get("fallback_font"))


@lru_cache(maxsize=64)
def _font(path: str, size: int, index: int = 0):
    return ImageFont.truetype(path, size, index=index)


_NOTDEF: dict = {}


def _glyph_bytes(font, ch: str) -> bytes:
    size = int(getattr(font, "size", 40))
    im = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(im).text((size // 2, size // 4), ch, font=font, fill=255)
    return im.tobytes()


@lru_cache(maxsize=4096)
def _has_glyph_cached(font_key, ch: str, font_ref) -> bool:
    return _glyph_bytes(font_ref, ch) != _NOTDEF[font_key]


def has_glyph(font, ch: str) -> bool:
    """Pillow can't ask a font directly; compare with how it draws a surely-missing char."""
    if ch.isspace():
        return True
    key = (font.path, font.size, getattr(font, "index", 0))
    if key not in _NOTDEF:
        _NOTDEF[key] = _glyph_bytes(font, "\U0010FFFD")
    return _has_glyph_cached(key, ch, font)


def font_runs(text: str, font, fallback) -> list[tuple[str, object]]:
    """Split plain text into runs by which font can draw them."""
    if fallback is None:
        return [(text, font)]
    runs: list[tuple[str, object]] = []
    for ch in text:
        f = font if has_glyph(font, ch) else fallback
        if runs and runs[-1][1] is f:
            runs[-1] = (runs[-1][0] + ch, f)
        else:
            runs.append((ch, f))
    return runs


def split_runs(text: str) -> list[tuple[str, bool]]:
    """[(text, is_emoji)] keeping order."""
    runs, pos = [], 0
    for m in EMOJI.finditer(text):
        if m.start() > pos:
            runs.append((text[pos:m.start()], False))
        runs.append((m.group(), True))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], False))
    return runs


def _emoji_image(seq: str, style: Style, height: int) -> Image.Image | None:
    if not style.emoji_font:
        return None
    f = _font(style.emoji_font, EMOJI_PX)
    seq = seq.replace("️", "") if len(seq) > 1 and not seq.startswith(("\U0001F1E6",)) else seq
    w = int(f.getlength(seq)) + 8 or EMOJI_PX
    img = Image.new("RGBA", (w, EMOJI_PX + 40), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((4, 10), seq, font=f, embedded_color=True)
    bbox = img.getbbox()
    if not bbox:
        return None
    img = img.crop(bbox)
    scale = height / img.height
    return img.resize((max(1, int(img.width * scale)), height), Image.LANCZOS)


def render_line(text: str, style: Style, size: int, weight: str = "bold",
                color=(255, 255, 255, 255), stroke=0) -> Image.Image:
    """One line of text (with emoji) on a transparent canvas, tightly cropped."""
    font = _font(style.font, size, style.index.get(weight, 0))
    fallback = _font(style.fallback_font, size) if style.fallback_font and Path(style.fallback_font).exists() else None
    ascent, descent = font.getmetrics()
    h = ascent + descent
    parts, total_w = [], 0
    for run, is_emoji in split_runs(text):
        if is_emoji:
            im = _emoji_image(run, style, int(size * 0.95))
            if im is None:
                continue
            parts.append(("img", im, total_w, None))
            total_w += im.width + int(size * 0.08)
        else:
            for piece, f in font_runs(run, font, fallback):
                parts.append(("txt", piece, total_w, f))
                total_w += int(f.getlength(piece))
    canvas = Image.new("RGBA", (max(total_w, 1) + stroke * 2 + 4, h + stroke * 2 + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    for kind, val, x, f in parts:
        if kind == "txt":
            dy = (ascent - f.getmetrics()[0]) if f is not font else 0
            d.text((x + stroke + 2, stroke + 2 + dy), val, font=f, fill=color,
                   stroke_width=stroke, stroke_fill=(0, 0, 0, 230))
        else:
            y = stroke + 2 + (h - val.height) // 2 + int(size * 0.04)
            canvas.alpha_composite(val, (x + stroke + 2, max(0, y)))
    return canvas


def fit_line(text, style, size, weight, max_w, min_size=28, **kw) -> Image.Image:
    """Shrink until the line fits max_w."""
    s = size
    while True:
        im = render_line(text, style, s, weight, **kw)
        if im.width <= max_w or s <= min_size:
            return im
        s = max(min_size, int(s * 0.92))


def wrap_line(text, style, size, weight, max_w) -> list[str]:
    """Split into 2 balanced rows (never a lone word), preferring a break at ' · '."""
    words = text.split()
    if len(words) < 2:
        return [text]
    best, best_key = [text], None
    for i in range(1, len(words)):
        a, b = words[:i], words[i:]
        at_dot = a[-1] == "·" or b[0] == "·"
        a = [w for w in a if w != "·"] if a[-1] == "·" else a
        b = b[1:] if b[0] == "·" else b
        if not a or not b:
            continue
        ra, rb = " ".join(a), " ".join(b)
        wa, wb = render_line(ra, style, size, weight).width, render_line(rb, style, size, weight).width
        orphan = len(a) == 1 or len(b) == 1
        key = (max(wa, wb) > max_w, orphan and not at_dot, not at_dot, max(wa, wb))
        if best_key is None or key < best_key:
            best, best_key = [ra, rb], key
    return best


def pill(im: Image.Image, pad_x=28, pad_y=14, radius=26, fill=(0, 0, 0, 150)) -> Image.Image:
    out = Image.new("RGBA", (im.width + pad_x * 2, im.height + pad_y * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=radius, fill=fill)
    out.alpha_composite(im, (pad_x, pad_y))
    return out


def safe_box(fmt_name: str, size: tuple[int, int], cfg: dict) -> tuple[int, int, int, int]:
    W, H = size
    z = cfg["style"]["safe_zone"][fmt_name]
    return int(W * z["left"]), int(H * z["top"]), int(W * (1 - z["right"])), int(H * (1 - z["bottom"]))


def section_layers(lines: list[str], fmt_name: str, size: tuple[int, int], cfg: dict, style: Style,
                   hook: bool = False, anchor: float = 0.62, top_min: int | None = None,
                   scale: float = 1.0) -> list[tuple[Image.Image, tuple[int, int]]]:
    """One full-frame transparent layer per line (so lines can appear one by one).

    First line is the heading (heavier, bigger). Block is centred horizontally in the safe
    box and vertically around `anchor` (fraction of the safe box height).
    """
    W, H = size
    x0, y0, x1, y1 = safe_box(fmt_name, size, cfg)
    max_w = (x1 - x0) - 60
    base = int(W * (0.085 if hook else 0.062)) if fmt_name == "short" else int(H * (0.075 if hook else 0.055))
    base = int(base * scale)
    imgs = []
    for i, line in enumerate(lines):
        first = i == 0
        size_ = int(base * ((1.25 if hook else 1.12) if first else (1.0 if hook else 0.82)))
        weight = "heavy" if first else "demi"
        # Wrap long lines onto 2 rows rather than shrinking them unreadably small.
        width = render_line(line, style, size_, weight).width
        if width <= max_w or width * 0.86 <= max_w:
            rows = [line]                       # fits, or fits after a small shrink
        else:
            rows = wrap_line(line, style, size_, weight, max_w)
        row_imgs = [fit_line(r, style, size_, weight, max_w, min_size=int(size_ * 0.75)) for r in rows]
        if first:
            row_imgs = [pill(r, fill=(0, 0, 0, 165)) for r in row_imgs]
        else:
            row_imgs = [pill(r, pad_x=22, pad_y=10, radius=20, fill=(0, 0, 0, 135)) for r in row_imgs]
        group = Image.new("RGBA", (max(r.width for r in row_imgs), sum(r.height for r in row_imgs) + 4 * (len(row_imgs) - 1)), (0, 0, 0, 0))
        yy = 0
        for r in row_imgs:
            group.alpha_composite(r, ((group.width - r.width) // 2, yy))
            yy += r.height + 4
        imgs.append(group)
    gap = int(H * 0.012)
    block_h = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    cy = y0 + (y1 - y0) * (0.45 if hook else anchor)
    y = int(max(y0, min(cy - block_h / 2, y1 - block_h)))
    if top_min is not None:
        y = max(y, top_min)  # e.g. below a photo; may dip into the bottom margin rather than cover the photo
    cx = (x0 + x1) // 2
    layers = []
    for im in imgs:
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        pos = (cx - im.width // 2, y)
        layer.alpha_composite(im, pos)
        layers.append((layer, pos))
        y += im.height + gap
    return layers


def label_layer(text: str, fmt_name: str, size: tuple[int, int], cfg: dict, style: Style) -> Image.Image:
    """Small corner tag, e.g. 'Representative visuals'."""
    x0, y0, _, _ = safe_box(fmt_name, size, cfg)
    im = pill(render_line(text, style, int(size[0] * (0.03 if fmt_name == "short" else 0.015)), "demi",
                          color=(255, 255, 255, 230)), pad_x=16, pad_y=6, radius=14, fill=(0, 0, 0, 120))
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    layer.alpha_composite(im, (x0, y0))
    return layer
