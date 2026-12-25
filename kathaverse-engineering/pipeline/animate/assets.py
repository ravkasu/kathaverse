"""SVG art to PIL images: eye/mouth variants, composites, backgrounds. Uses resvg (free, offline)."""
from __future__ import annotations

import io
import math
import re
from pathlib import Path

from PIL import Image

ROOT_TAG = re.compile(r"<svg\b[^>]*>", re.S)


# Some tools add C2PA provenance metadata (c2pa:... tags) to SVG files without declaring the
# namespace, which makes the SVG parser fail. It has no effect on the picture, so drop it.
C2PA_BLOCK = re.compile(r"<(c2pa:[\w.-]+)\b[^>]*?(?:/>|>.*?</\1\s*>)", re.S)
C2PA_ATTR = re.compile(r"\s(?:xmlns:)?c2pa:?[\w.-]*=\"[^\"]*\"")


def clean(svg_text: str) -> str:
    if "c2pa" not in svg_text:
        return svg_text
    return C2PA_ATTR.sub("", C2PA_BLOCK.sub("", svg_text))


def rasterize(svg_text: str, width: int | None = None, height: int | None = None) -> Image.Image:
    import resvg_py
    svg_text = clean(svg_text)
    kw = {}
    if width:
        kw["width"] = int(width)
    if height:
        kw["height"] = int(height)
    data = bytes(resvg_py.svg_to_bytes(svg_string=svg_text, **kw))
    return Image.open(io.BytesIO(data)).convert("RGBA")


def variant(svg_text: str, eyes: str = "open", mouth: str = "closed") -> str:
    """Hide the unused eye/mouth group. Art marks them <g id="eyes-open|eyes-closed|mouth-open|mouth-closed">."""
    hide = ["eyes-closed" if eyes == "open" else "eyes-open",
            "mouth-open" if mouth == "closed" else "mouth-closed"]
    for gid in hide:
        svg_text = svg_text.replace(f'<g id="{gid}"', f'<g id="{gid}" display="none"')
    return svg_text


def _viewbox(svg_text: str) -> str:
    tag = ROOT_TAG.search(svg_text).group(0)
    m = re.search(r'viewBox="([^"]+)"', tag)
    if not m:
        raise ValueError("SVG root has no viewBox")
    return m.group(1)


def composite(spec: dict, root: Path) -> str:
    """Stack several SVGs into one (e.g. Murugan riding his peacock) with nested <svg> elements."""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{spec["viewBox"]}">']
    for layer in spec["layers"]:
        text = (root / layer["svg"]).read_text()
        vb = _viewbox(text)
        inner = ROOT_TAG.sub(
            f'<svg x="{layer["x"]}" y="{layer["y"]}" width="{layer["width"]}" '
            f'height="{layer["height"]}" viewBox="{vb}">', text, count=1)
        parts.append(re.sub(r"<\?xml[^>]*\?>", "", inner))
    parts.append("</svg>")
    return "\n".join(parts)


def resize_root(svg_text: str, width: int, height: int, stretch: bool = False) -> str:
    vb = _viewbox(svg_text)
    par = ' preserveAspectRatio="none"' if stretch else ""
    return ROOT_TAG.sub(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{width}" '
                        f'height="{height}"{par}>', svg_text, count=1)


class Sprites:
    """Character images per (id, eyes, mouth), cropped to the art and scaled to frame size."""

    def __init__(self, manifest: dict, root: Path, H: int, mood: str | None = None):
        self.manifest, self.root, self.H = manifest, root, H
        self.mood = mood                    # set = draw in the cinematic look under this light
        self._cache: dict = {}

    def svg_text(self, cid: str) -> str:
        spec = self.manifest["characters"][cid]
        if "composite" in spec:
            return composite(spec["composite"], self.root)
        return (self.root / spec["svg"]).read_text()

    def get(self, cid: str, eyes: str = "open", mouth: str = "closed") -> Image.Image:
        key = (cid, eyes, mouth)
        if key in self._cache:
            return self._cache[key]
        spec = self.manifest["characters"][cid]
        target_h = max(8, int(spec["height"] * self.H))
        text = self.svg_text(cid)
        vb = [float(v) for v in _viewbox(text).split()]
        # render at ~2x the final size, crop to the drawn pixels, then scale down (clean edges)
        scale = (1.25 if self.mood else 2) * target_h / vb[3]
        big_w, big_h = int(vb[2] * scale), int(vb[3] * scale)
        bbox_key = (cid, "bbox")
        if bbox_key not in self._cache:
            self._cache[bbox_key] = rasterize(resize_root(variant(text), big_w, big_h)).getbbox()
        svg = resize_root(variant(text, eyes, mouth), big_w, big_h)
        if self.mood:
            from . import cinematic
            img = cinematic.relight(clean(svg), big_w, big_h, self.mood, rasterize,
                                    self._cache.setdefault((cid, "parts"), {}))
        else:
            img = rasterize(svg)
        img = img.crop(self._cache[bbox_key])
        w = max(1, round(img.width * target_h / img.height))
        img = img.resize((w, target_h), Image.LANCZOS)
        self._cache[key] = img
        return img


def background(spec: dict, root: Path, W: int, H: int) -> Image.Image:
    text = (root / spec["svg"]).read_text()
    vb = [float(v) for v in _viewbox(text).split()]
    if spec.get("spin"):
        side = int(math.ceil(math.hypot(W, H))) + 8
        return rasterize(resize_root(text, side, side, stretch=True))
    if spec.get("scroll"):
        return rasterize(resize_root(text, int(vb[2] * H / vb[3]), H))
    return rasterize(resize_root(text, W, H))
