"""Visual polish layers: colour grade + vignette, light rays, floating particles, character glow.

All optional and set per scene in the episode JSON, so older episodes render exactly as before:
  "light": "golden" | "dawn" | "dusk" | "night" | "divine"   colour grade + vignette (+ rays for golden/divine)
  "particles": "dust" | "sparkles" | "petals" | "snow" | "fireflies"
  characters[i].glow: "#ffd76a"                                soft pulsing aura behind that character
Everything is a pure function of time (seeded), so frames are reproducible.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

LIGHTS = {
    # tint RGB, tint strength, vignette strength, rays colour or None
    "golden": ((255, 196, 110), 0.10, 0.38, (255, 226, 150)),
    "dawn": ((255, 170, 140), 0.10, 0.35, None),
    "dusk": ((190, 110, 160), 0.12, 0.45, None),
    "night": ((60, 80, 160), 0.14, 0.55, None),
    "divine": ((255, 236, 170), 0.08, 0.30, (255, 244, 200)),
}
PARTICLES = {
    # count, colours, radius range (fraction of H), drift (fraction of H per second, x, y), twinkle
    "dust": (40, [(255, 236, 190)], (0.0015, 0.004), (0.006, -0.008), False),
    "sparkles": (36, [(255, 240, 160), (255, 255, 255)], (0.002, 0.005), (0.0, -0.02), True),
    "petals": (22, [(255, 140, 160), (255, 190, 90), (255, 255, 255)], (0.004, 0.007), (0.02, 0.035), False),
    "snow": (60, [(255, 255, 255), (230, 240, 255)], (0.0015, 0.004), (0.004, 0.03), False),
    "fireflies": (26, [(255, 230, 120)], (0.002, 0.0045), (0.004, -0.004), True),
}


def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class FX:
    def __init__(self, scene: dict, W: int, H: int):
        self.W, self.H = W, H
        self.light = scene.get("light")
        self.particles = scene.get("particles")
        if self.light and self.light not in LIGHTS:
            raise ValueError(f"unknown light {self.light!r}")
        if self.particles and self.particles not in PARTICLES:
            raise ValueError(f"unknown particles {self.particles!r}")
        self._grade = self._vignette = self._rays = None
        self._ray_mask = None
        if self.light:
            tint, ts, vs, rays = LIGHTS[self.light]
            self._grade = Image.new("RGBA", (W, H), (*tint, int(255 * ts)))
            self._vignette = self._make_vignette(vs)
            self._rays = self._make_rays(rays) if rays else None
        self._parts = self._make_particles() if self.particles else []
        self._dots: dict = {}
        self._glows: dict = {}

    # --- builders (once per scene) ------------------------------------------------------
    def _make_vignette(self, strength: float) -> Image.Image:
        w, h = 160, 90
        m = Image.new("L", (w, h))
        px = m.load()
        for y in range(h):
            for x in range(w):
                d = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) / math.sqrt(2)
                px[x, y] = int(255 * strength * max(0.0, (d - 0.45) / 0.55) ** 1.6)
        alpha = m.resize((self.W, self.H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(self.H / 60))
        v = Image.new("RGBA", (self.W, self.H), (10, 6, 20, 0))
        v.putalpha(alpha)
        return v

    def _make_rays(self, colour) -> Image.Image:
        """Soft beams fanning down from the top-right, drawn large so they can sway."""
        W, H = self.W, self.H
        side = int(math.hypot(W, H) * 1.3)
        img = Image.new("L", (side, side))
        d = ImageDraw.Draw(img)
        cx, cy = side // 2, side // 2
        rnd = random.Random(7)
        for k in range(9):
            a = math.radians(-60 + k * 15 + rnd.uniform(-4, 4))
            wdt = math.radians(rnd.uniform(2.5, 5.5))
            r = side
            d.polygon([(cx, cy), (cx + r * math.sin(a - wdt), cy + r * math.cos(a - wdt)),
                       (cx + r * math.sin(a + wdt), cy + r * math.cos(a + wdt))], fill=rnd.randint(40, 70))
        img = img.filter(ImageFilter.GaussianBlur(H / 40))
        # fade the beams out with distance from the source
        fade = Image.radial_gradient("L").resize((side, side)).point(lambda v: 255 - v)
        img = ImageChops.multiply(img, fade)
        out = Image.new("RGBA", (side, side), (*colour, 0))
        out.putalpha(img)
        return out

    def _make_particles(self) -> list[dict]:
        n, cols, (r0, r1), _, _ = PARTICLES[self.particles]
        rnd = random.Random(sum(map(ord, self.particles)))
        return [{"x": rnd.random(), "y": rnd.random(), "r": rnd.uniform(r0, r1), "c": rnd.choice(cols),
                 "ph": rnd.uniform(0, 6.28), "sp": rnd.uniform(0.6, 1.4)} for _ in range(n)]

    def _dot(self, radius: int, colour) -> Image.Image:
        key = (radius, colour)
        if key not in self._dots:
            s = radius * 6 + 2
            m = Image.new("L", (s, s))
            ImageDraw.Draw(m).ellipse((s / 2 - radius, s / 2 - radius, s / 2 + radius, s / 2 + radius), fill=255)
            halo = m.filter(ImageFilter.GaussianBlur(radius * 1.2))
            m = ImageChops.lighter(m, halo.point(lambda v: int(v * 0.8)))
            dot = Image.new("RGBA", (s, s), (*colour, 0))
            dot.putalpha(m)
            self._dots[key] = dot
        return self._dots[key]

    # --- per frame ----------------------------------------------------------------------
    def glow(self, sprite: Image.Image, colour: str, t: float) -> tuple[Image.Image, int]:
        """Aura image for a sprite (cached per sprite size) and the padding to offset it by."""
        key = (sprite.size, colour)
        pad = int(self.H * 0.06)
        if key not in self._glows:
            a = sprite.getchannel("A")
            big = Image.new("L", (sprite.width + 2 * pad, sprite.height + 2 * pad))
            big.paste(a, (pad, pad))
            big = big.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(pad / 2.2))
            img = Image.new("RGBA", big.size, (*_hex(colour), 0))
            img.putalpha(big)
            self._glows[key] = img
        k = 0.75 + 0.25 * math.sin(2 * math.pi * t / 2.2)
        g = self._glows[key].copy()
        g.putalpha(g.getchannel("A").point(lambda v: int(v * k)))
        return g, pad

    def _swayed_rays(self, ang: float) -> Image.Image:
        """The visible window of the beams turned by ang degrees. Same picture as rotating the whole
        (much larger) beam image and cropping it, but only the pixels on screen are computed."""
        if self._ray_mask is None:
            self._ray_mask = self._rays.getchannel("A")
        side = self._ray_mask.width
        c, r = side / 2, -math.radians(ang)
        cos, sin = math.cos(r), math.sin(r)
        ox, oy = side // 2 - int(self.W * 0.82), side // 2 + int(self.H * 0.08)
        dx, dy = ox - c, oy - c
        out = self._ray_mask.transform((self.W, self.H), Image.AFFINE,
                                       (cos, sin, cos * dx + sin * dy + c, -sin, cos, -sin * dx + cos * dy + c),
                                       resample=Image.BILINEAR)
        if ox < 0:                          # left of the beam image there is no light
            out.paste(0, (0, 0, -ox, self.H))
        return out

    def after_characters(self, frame: Image.Image, t: float) -> Image.Image:
        """Particles, rays, grade and vignette over the drawn scene (before captions)."""
        W, H = self.W, self.H
        if self._parts:
            _, _, _, (vx, vy), twinkle = PARTICLES[self.particles]
            for p in self._parts:
                x = (p["x"] + vx * t * p["sp"] * H / W + 0.01 * math.sin(t * 0.9 + p["ph"])) % 1.0
                y = (p["y"] + vy * t * p["sp"] + 0.008 * math.sin(t * 1.3 + p["ph"])) % 1.0
                a = 0.5 + 0.5 * math.sin(t * 3.0 * p["sp"] + p["ph"]) if twinkle else 0.85
                if a < 0.08:
                    continue
                dot = self._dot(max(1, int(p["r"] * H)), p["c"])
                if a < 0.98:
                    dot = dot.copy()
                    dot.putalpha(dot.getchannel("A").point(lambda v: int(v * a)))
                px, py = int(x * W - dot.width / 2), int(y * H - dot.height / 2)
                if px >= 0 and py >= 0:
                    frame.alpha_composite(dot, (px, py))
        if self._rays is not None:
            ang = 4 * math.sin(2 * math.pi * t / 9.0)
            mask = self._swayed_rays(ang)
            k = 0.8 + 0.2 * math.sin(2 * math.pi * t / 5.0)
            crop = Image.new("RGBA", (W, H), (*self._rays.getpixel((0, 0))[:3], 0))
            crop.putalpha(mask.point(lambda v: int(v * k)))
            frame = Image.alpha_composite(frame, crop)
        if self._grade is not None:
            frame = Image.alpha_composite(frame, self._grade)
            frame = Image.alpha_composite(frame, self._vignette)
        return frame
