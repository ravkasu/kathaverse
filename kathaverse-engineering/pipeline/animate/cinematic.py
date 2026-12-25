"""The "cinematic" look (owner's choice, 25 Dec 2026): sculpted figures in orange lamplight against teal
moonlight, soft backgrounds, cuts to close-ups, small quiet captions, no labels. See docs/CINEMATIC_STYLE.md.

Switched on per episode with "look": "cinematic" (the whole existing cast and all backgrounds work).
Per scene, all optional:
  "mood": "lamp" (default) | "moon" | "dawn" | "day" | "divine"
  "shots": [{"at": 0, "zoom": 1.0}, {"at": 3.5, "on": "shiva", "zoom": 2.1}]   seconds into the scene
Without "shots" the camera cuts by itself: wide first, then a close-up of whoever speaks.
"""
from __future__ import annotations

import copy
import math
import re
import xml.etree.ElementTree as ET
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageFilter

SS = 1.5                     # main video scenes are drawn this much larger, so close-ups stay sharp
MOODS = {
    # key light, rim light, ambient, how much brighter; background: tint, brightness, key pool strength
    "lamp": dict(key=(1.0, .60, .26), rim=(.16, .62, .74), amb=.40, k=1.0, bg=(.74, .84, .86), pool=(255, 138, 46), pool_a=.62),
    "moon": dict(key=(.62, .80, .92), rim=(.24, .82, .95), amb=.36, k=.9, bg=(.24, .50, .62), pool=(110, 225, 230), pool_a=.34),
    "dawn": dict(key=(1.0, .78, .46), rim=(1.0, .70, .38), amb=.44, k=1.1, bg=(.92, .72, .50), pool=(255, 205, 120), pool_a=.60),
    "day": dict(key=(1.0, .90, .72), rim=(.45, .74, .80), amb=.52, k=1.1, bg=(.72, .76, .70), pool=(255, 220, 150), pool_a=.40),
    "divine": dict(key=(1.0, .86, .58), rim=(.40, .85, .95), amb=.46, k=1.1, bg=(.40, .56, .66), pool=(255, 226, 150), pool_a=.80),
}
RAW_IDS = {"face-raw", "eyes-open", "eyes-closed", "mouth-open", "mouth-closed"}     # faces stay crisp
NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", NS[1:-1])


@lru_cache(maxsize=4)
def _noise(w: int, h: int) -> np.ndarray:
    rng, out = np.random.default_rng(3), np.zeros((h, w), np.float32)
    for cell, amp in ((5, .35), (22, .4), (90, .25)):
        g = Image.fromarray((rng.random((h // cell + 2, w // (cell * 2) + 2)) * 255).astype(np.uint8))
        out += amp * np.asarray(g.resize((w, h), Image.BICUBIC), np.float32) / 255
    return out - out.mean()


def shade(part: Image.Image, r: float, mood: dict, side: int = -1, grain: float = .10) -> Image.Image:
    """Round off one flat part and light it: its outline is inflated into a height map."""
    pad = int(r * 2) + 3
    big = Image.new("RGBA", (part.width + 2 * pad, part.height + 2 * pad), (0, 0, 0, 0))
    big.paste(part, (pad, pad))
    a = big.getchannel("A")
    q = 4 if r >= 24 else 2 if r >= 8 else 1
    small = a.resize((max(2, a.width // q), max(2, a.height // q)), Image.BOX)
    h = sum(np.asarray(small.filter(ImageFilter.GaussianBlur(max(.6, r * f / q))), np.float32) / 255 * w for f, w in ((1, .6), (.4, .4)))
    gy, gx = np.gradient(h * r / q * 1.7)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)

    def up(x):
        return np.asarray(Image.fromarray(x.astype(np.float32)).resize(big.size, Image.BICUBIC))
    nx, ny, nz = up(-gx * nz), up(-gy * nz), up(nz)
    lamp = np.clip(nx * side * .74 + ny * .22 + nz * .52, 0, 1) ** 1.2
    rim = np.clip(-nx * side * .92 - ny * .30 + nz * .10, 0, 1) ** 1.5
    key_c, rim_c = np.array(mood["key"], np.float32), np.array(mood["rim"], np.float32)
    light = key_c * (lamp * 1.45 * mood["k"])[..., None] + rim_c * (rim * 1.7)[..., None] + mood["amb"] * np.array((.78, .84, 1), np.float32)
    rgb = np.asarray(big.convert("RGB"), np.float32) / 255
    out = rgb * light * (1 + grain * 2 * _noise(*big.size))[..., None] + rim_c * (rim ** 3 * .20)[..., None]
    res = Image.fromarray((np.clip(1 - np.exp(-out * 1.5), 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    res.putalpha(a)
    return res.crop((pad, pad, pad + part.width, pad + part.height))


def _parts(root: ET.Element):
    """Top-level shapes in drawing order; plain groups are opened up so each limb gets its own light."""
    def walk(el, chain):
        for ch in el:
            if not isinstance(ch.tag, str) or ch.tag in (NS + "defs", NS + "title", NS + "desc"):
                continue
            gid = ch.get("id", "")
            plain = ch.tag == NS + "g" and gid not in RAW_IDS and not any(k in ch.attrib for k in ("filter", "mask", "clip-path", "opacity"))
            if plain and len(ch) <= 40:
                yield from walk(ch, chain + [ch.attrib])
            else:
                yield ch, chain, gid in RAW_IDS or ch.get("display") == "none"
    yield from walk(root, [])


def relight(svg_text: str, width: int, height: int, mood: str, rasterize, cache: dict | None = None) -> Image.Image:
    """Draw an ordinary Kathaverse SVG character in the cinematic look. cache keeps finished parts, so
    the blink and speech versions of a figure only draw their faces again."""
    cache = {} if cache is None else cache
    m = MOODS[mood]
    root = ET.fromstring(re.sub(r"<\?xml[^>]*\?>", "", svg_text))
    defs = [d for d in root.iter(NS + "defs")]
    vb = root.get("viewBox")
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for el, chain, raw in _parts(root):
        if el.get("display") == "none":
            continue
        svg = ET.Element(NS + "svg", {"viewBox": vb, "width": str(width), "height": str(height)})
        if root.get("fill"):
            svg.set("fill", root.get("fill"))
        for d in defs:
            svg.append(copy.deepcopy(d))
        at = svg
        for attrs in chain:
            at = ET.SubElement(at, NS + "g", {k: v for k, v in attrs.items() if k != "id"})
        at.append(copy.deepcopy(el))
        text = ET.tostring(svg, encoding="unicode")
        if text in cache:
            if cache[text]:
                out.alpha_composite(*cache[text])
            continue
        im = rasterize(text)
        box = im.getbbox()
        if not box:
            cache[text] = None
            continue
        crop = im.crop(box)
        if not raw:
            # soft, see-through shapes (shadows, cheeks) and thin lines are not solid objects: tint only
            solid = np.asarray(crop.getchannel("A"), np.float32)
            area = float((solid > 128).sum())
            peri = float((np.abs(np.diff((solid > 128).astype(np.int8), axis=0)).sum() + np.abs(np.diff((solid > 128).astype(np.int8), axis=1)).sum())) + 1
            thick = 2 * area / peri                     # mean half-thickness of the shape
            crop = shade(crop, max(2.0, min(thick * 1.15, height * .07)), m, grain=.10 if thick > height * .01 else .03)
        cache[text] = (crop, box[:2])
        out.alpha_composite(crop, box[:2])
    return out


def relight_background(im: Image.Image, mood: str) -> Image.Image:
    """Darker, colour-washed and slightly soft, with a pool of light on the lamp side."""
    m = MOODS[mood]
    W, H = im.size
    rgb = im.convert("RGB")
    grey = rgb.convert("L").convert("RGB")
    arr = np.asarray(Image.blend(rgb, grey, .38), np.float32) / 255
    arr = arr ** 1.25 * np.array(m["bg"], np.float32) * 1.05
    arr *= (1 + .16 * _noise(W, H))[..., None]
    q = 8
    y, x = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    d = np.hypot((x * q - W * .22) / (H * .85), (y * q - H * .52) / (H * .85))
    pool = np.asarray(Image.fromarray(np.exp(-d ** 2 * 2.4).astype(np.float32)).resize((W, H), Image.BICUBIC))
    col = np.array(m["pool"], np.float32) / 255
    arr = arr * (1 + 1.1 * m["pool_a"] * pool[..., None] * col) + .22 * m["pool_a"] * pool[..., None] * col
    out = Image.fromarray((np.clip(1 - np.exp(-arr * 1.45), 0, 1) * 255).astype(np.uint8))
    return out.filter(ImageFilter.GaussianBlur(H / 540)).convert("RGBA")


def soft(im: Image.Image) -> Image.Image:
    """Out-of-focus version for close-ups."""
    w, h = im.size
    return im.convert("RGB").resize((w // 6, h // 6), Image.BOX).filter(ImageFilter.GaussianBlur(h / 6 / 60)).resize((w, h), Image.BICUBIC).convert("RGBA")


# ---------------------------------------------------------------------------------- camera
def shots(scene: dict, item: dict, speaks) -> list[dict]:
    """The scene's cuts: [{"at", "on" (character id or None), "zoom"}], in time order."""
    if scene.get("shots"):
        return sorted(scene["shots"], key=lambda s: s["at"])
    out = [{"at": 0.0, "zoom": 1.0}]
    ids = [c["id"] for c in scene.get("characters", [])]
    for i, ln in enumerate(item["lines"]):
        at = max(0.0, ln["start"] - item["start"] - .15)
        who = next((c for c in ids if speaks(c, ln["speaker"])), None)
        if who:
            out.append({"at": at, "on": who, "zoom": 2.15 if i % 2 else 1.75})
        elif len(ids) and i % 2:                         # nobody on screen speaks: look at one of them
            out.append({"at": at, "on": ids[i // 2 % len(ids)], "zoom": 1.6})
        else:
            out.append({"at": at, "zoom": 1.0})
    # hold every cut at least 1.4 s, and never open a scene on a close-up for less than that
    kept = [out[0]]
    for s in out[1:]:
        if s["at"] - kept[-1]["at"] < 1.4:
            kept[-1] = {**s, "at": kept[-1]["at"]} if kept[-1]["at"] > 0 or s["at"] < .7 else kept[-1]
        else:
            kept.append(s)
    return kept


def shot_at(cuts: list[dict], t: float, dur: float) -> tuple[dict, float]:
    """The shot on screen at t and how far through it we are (0..1)."""
    k = max(i for i, s in enumerate(cuts) if s["at"] <= t or i == 0)
    end = cuts[k + 1]["at"] if k + 1 < len(cuts) else dur
    return cuts[k], min(1.0, max(0.0, (t - cuts[k]["at"]) / max(end - cuts[k]["at"], .1)))


@lru_cache(maxsize=4)
def _vignette(w: int, h: int) -> Image.Image:
    y, x = np.mgrid[0:h // 4, 0:w // 4]
    d = np.hypot(x / (w / 4) - .5, y / (h / 4) - .5)
    v = 255 * (1 - .75 * np.clip(d - .30, 0, 1) ** 1.1)
    return Image.fromarray(v.clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR).convert("RGB")


_CURVE = [round(255 * ((v / 255) * .55 + .45 * (3 * (v / 255) ** 2 - 2 * (v / 255) ** 3)) ** 1.04) for v in range(256)] * 3


def finish(frame: Image.Image) -> Image.Image:
    """Bloom, contrast and vignette on the final-size picture."""
    rgb = frame.convert("RGB")
    w, h = rgb.size
    hi = rgb.resize((w // 6, h // 6), Image.BOX).point(lambda v: max(0, v - 140) * 1.1).filter(ImageFilter.GaussianBlur(min(w, h) / 120))
    rgb = ImageChops.screen(rgb, hi.resize((w, h), Image.BILINEAR)).point(_CURVE)
    return ImageChops.multiply(rgb, _vignette(w, h)).convert("RGBA")
