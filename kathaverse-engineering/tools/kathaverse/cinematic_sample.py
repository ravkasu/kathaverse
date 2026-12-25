"""A 34 s vertical sample of the cinematic look: Kannappa offers his eye (no narrator, three spoken lines).

    python tools/kathaverse/cinematic_sample.py sheet  out.png     # small stills of every shot
    python tools/kathaverse/cinematic_sample.py render out.mp4 [shot,shot]
    python tools/kathaverse/cinematic_sample.py join   out.mp4     # sound and assembly only
"""
from __future__ import annotations

import math
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from cinematic_art import (CH, CW, H, LAMP, MOON, PAD, W, glow, kannappa_back, kannappa_bust, lamp, linga, lit,
                           lit_pillar, raster, shiva, stack)
from pipeline.animate import voice

FPS = 30
WORK = Path(tempfile.gettempdir()) / "kathaverse-cinematic"
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
SHOTS = [("shrine", 5.0), ("tears", 3.6), ("sees", 4.4), ("offer", 4.6), ("blaze", 2.6), ("shiva", 8.0), ("dawn", 5.4)]
VOICES = {"kannappa": {"voice": "en-IN-PrabhatNeural", "rate": "-22%", "pitch": "-6Hz"},
          "shiva": {"voice": "en-IN-PrabhatNeural", "rate": "-26%", "pitch": "-26Hz"}}
# shot, seconds into it, who, spoken, [(caption, share of the line)]
LINES = [("sees", 1.1, "kannappa", "My Lord... you are crying.", [("my Lord\nyou are crying", 1)]),
         ("offer", 0.7, "kannappa", "Then take my eye.", [("then take my eye", 1)]),
         ("shiva", 1.0, "shiva", "Stop, Kannappa. You already gave me your heart.",
          [("stop, Kannappa", .36), ("you already gave me\nyour heart", .64)])]


def start_of(name):
    t = 0.0
    for n, d in SHOTS:
        if n == name:
            return t
        t += d
    raise KeyError(name)


def total():
    return sum(d for _, d in SHOTS)


# ------------------------------------------------------------------ backgrounds
def grad(stops, vertical=True):
    d = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    v = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return raster(f'<rect x="{-PAD}" y="{-PAD}" width="{CW}" height="{CH}" fill="url(#q)"/>', f'<linearGradient id="q" {v}>{d}</linearGradient>')


def bricks(y1, col="#475450", side=-1, **kw):
    rng, out = np.random.default_rng(9), []
    for r, y in enumerate(range(-PAD, y1, 128)):
        x = -PAD - 260 + (r % 2) * 130
        while x < CW:
            w = int(rng.integers(230, 330))
            out.append(f'<rect x="{x}" y="{y}" width="{w-5}" height="{min(123, y1-y)}" rx="7" fill="{col}"/>')
            x += w
    return lit("".join(out), 10, side=side, grain=.3, amb=.26, **kw)


def floor(y0, col="#54706f", side=-1, **kw):
    out, ys = [], [y0 + (CH - PAD - y0) * (i / 5) ** 1.5 for i in range(6)]
    for a, b in zip(ys, ys[1:]):
        for i in range(-6, 8):
            f = lambda x, y: 540 + x * (0.62 + 0.9 * (y - y0) / (CH - y0))
            out.append(f'<path d="M{f(i*210,a)+3:.0f} {a+2:.0f} L{f(i*210+210,a)-3:.0f} {a+2:.0f} L{f(i*210+210,b)-4:.0f} {b-3:.0f} L{f(i*210,b)+4:.0f} {b-3:.0f}Z" fill="{col}"/>')
    base = raster(f'<rect x="{-PAD}" y="{y0}" width="{CW}" height="{CH}" fill="#0d1d20"/>')
    return stack(base, lit("".join(out), 7, side=side, grain=.18, amb=.4, **kw))


def reflect(im, y, strength=.26):
    """Soft mirror of a layer in the polished floor below y."""
    y += PAD
    src = im.crop((0, max(0, 2 * y - CH), CW, y)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(9))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fade = np.linspace(strength, 0, src.height, dtype=np.float32)[:, None]
    src.putalpha(Image.fromarray((np.asarray(src.getchannel("A"), np.float32) * fade).astype(np.uint8)))
    out.paste(src, (0, y))
    return out


def light(*gl):
    return raster("".join(b for _, b in gl), "".join(a for a, _ in gl))


def blur(im, r):
    q = im.convert("RGBa").resize((CW // 4, CH // 4), Image.BOX).filter(ImageFilter.GaussianBlur(r / 4))
    return q.resize((CW, CH), Image.BICUBIC).convert("RGBA")


def hall(gold=False):
    """Inside the hill shrine: lamplit stone on the left, moonlight through a doorway on the right."""
    rim = (1.0, .74, .36) if gold else MOON
    sky = [(0, "#f0a04a"), (.6, "#ffd58a"), (1, "#fff0c4")] if gold else [(0, "#0a3a4a"), (.6, "#1c7f90"), (1, "#5cc0c4")]
    wall = bricks(1330, rim=rim)
    door = raster('<path d="M640 1340 L640 520 Q640 330 800 300 Q960 330 960 520 L960 1340Z" fill="url(#d)"/>'
                  + ('<circle cx="800" cy="760" r="92" fill="#fffbe6"/>' if gold else
                     '<circle cx="838" cy="560" r="58" fill="#eafbf4"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#dff" opacity=".8"/>' for x, y, r in ((700, 480, 3), (740, 640, 2), (900, 700, 3), (690, 760, 2), (930, 480, 2))))
                  + f'<path d="M640 1090 Q720 990 800 1050 Q880 960 960 1040 L960 1340 L640 1340Z" fill="{"#a8622c" if gold else "#0b3440"}"/>'
                  + f'<path d="M640 1180 Q760 1110 960 1170 L960 1340 L640 1340Z" fill="{"#7a4420" if gold else "#082832"}"/>',
                  '<linearGradient id="d" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in sky) + "</linearGradient>")
    frame = lit('<path fill-rule="evenodd" d="M574 1350 L574 510 Q574 270 800 232 Q1026 270 1026 510 L1026 1350 L960 1350 L960 520 Q960 330 800 300 Q640 330 640 520 L640 1350Z" fill="#6d8f90"/>', 16, rim=rim, grain=.25)
    knobs = lit("".join(f'<circle cx="{x}" cy="{y}" r="17" fill="#7fa09c"/>' for x in (607, 993) for y in range(560, 1320, 92)), 9, rim=rim)
    p1, p2 = lit_pillar(60, 176, 1470, rim=rim), lit_pillar(480, 118, 1360, tone="#40666c", rim=rim)
    return stack(wall, door, frame, knobs, p2, p1)


# ------------------------------------------------------------------ shots: layers + camera
class Shot:
    """layers: [(image, depth)] back to front. depth 0 = far, 1 = subject, >1 = foreground."""

    def __init__(self, name):
        self.name, self.dur = name, dict(SHOTS)[name]
        self.flames, self.alt, self.blazes, self.tint = [], {}, [], None
        self.embers = (255, 176, 84)
        self.cam = lambda u: (1.02 + .07 * u, 0, 0)              # zoom, pan x, pan y
        getattr(self, "_" + name)()

    def _shrine(self):
        back, fl = hall(), floor(1330)
        L = linga(600, 1150, .98)
        lmp = stack(lamp(250, 1010, 1.12), lamp(960, 1080, .88))
        self.layers = [(stack(back, fl, reflect(back, 1330, .3), light(glow(250, 960, 620, "#ff9a3a", .62), glow(960, 1040, 420, "#ff9a3a", .4), glow(800, 640, 420, "#5fd8dc", .32))), .35),
                       (stack(reflect(L, 1375, .3), L, lmp), .8), (kannappa_back(420, 1450, 1.12), 1.25)]
        self.flames = [(250, 1000, 1.15, 1, .8), (960, 1072, .9, 2, .8)]
        self.cam = lambda u: (1.0 + .13 * u, 12 - 22 * u, 10 * u)

    def _tears(self):
        bk = blur(stack(hall(), floor(1330), light(glow(200, 900, 700, "#ff8a2a", .75))), 22)
        L = linga(560, 1360, 2.0)
        self.layers = [(bk, .3), (L, 1)]
        self.tear = True
        self.cam = lambda u: (1.02 + .09 * u, 0, -14 * u)

    def _bust(self, x, y, s, look, tears, warm=.8):
        bk = blur(stack(hall(), light(glow(140, 900, 760, "#ff8a2a", warm), glow(900, 700, 520, "#49c8d0", .4))), 26)
        self.layers = [(bk, .3), (None, 1)]
        for c in (False, True):
            for m in ("closed", "open"):
                self.alt[(c, m)] = kannappa_bust(x, y, s, closed=c, mth=m, look=look, tears=tears)
        self.who = "kannappa"

    def _sees(self):
        self._bust(560, 900, 1.72, (-4, 3), False)
        self.cam = lambda u: (1.01 + .08 * u, 14 - 26 * u, 0)

    def _offer(self):
        self._bust(520, 930, 2.15, (0, 4), True, 1.0)
        self.close_at = .62
        self.cam = lambda u: (1.02 + .1 * u, -8 + 16 * u, -8 * u)

    def _blaze(self):
        bk = blur(stack(hall(), floor(1330), light(glow(560, 900, 900, "#ffb04a", .7))), 16)
        self.layers = [(bk, .3), (linga(560, 1240, 1.5, k=1.25), 1)]
        self.blazes = [(560, 940)]
        self.cam = lambda u: (1.02 + .2 * u * u, 0, 0)

    def _shiva(self):
        rng = np.random.default_rng(4)
        sky = grad([(0, "#04161f"), (.55, "#0c4a5a"), (1, "#1a7a86")])
        stars = "".join(f'<circle cx="{rng.uniform(-PAD, W+PAD):.0f}" cy="{rng.uniform(-PAD, 1100):.0f}" r="{rng.uniform(1, 3.4):.1f}" fill="#e6ffff" opacity="{rng.uniform(.3, .95):.2f}"/>' for _ in range(120))
        moon = lit('<circle cx="540" cy="700" r="400" fill="#e8f7ea"/>', 60, key=(.95, .95, .8), rim=(.5, .9, .95), amb=.75, grain=.05)
        mare = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#7fb8b4" opacity=".2"/>' for x, y, a, b in ((330, 560, 90, 60), (770, 840, 110, 70), (700, 470, 60, 40), (300, 860, 60, 44)))
        hills = raster('<path d="M-120 1500 L120 1270 L300 1420 L520 1210 L760 1430 L940 1290 L1200 1480 L1200 2060 L-120 2060Z" fill="#0a3644"/><path d="M-120 1640 Q300 1500 620 1620 Q900 1540 1200 1620 L1200 2060 L-120 2060Z" fill="#062730"/>')
        self.layers = [(stack(sky, raster(stars), light(glow(540, 700, 860, "#9ff0ea", .55)), moon, raster(mare)), .15), (hills, .45), (None, 1)]
        for c in (False, True):
            for m in ("closed", "open"):
                self.alt[(c, m)] = shiva(508, 770, .98, closed=c, mth=m, side=-1, key=(1, .74, .46), rim=(.3, .85, .95), k=.92, m=1.1)
        self.who = "shiva"
        self.embers = (190, 250, 246)
        self.cam = lambda u: (1.0 + .075 * u, 0, 34 - 48 * u)

    def _dawn(self):
        gold = (1, .8, .46)
        back, fl = hall(True), floor(1330, col="#a88458", rim=gold)
        big = shiva(560, 560, .92, closed=True, key=(1, .82, .5), rim=gold, k=1.15)
        melt = np.clip((1190 + PAD - np.arange(CH)) / 330, 0, 1).astype(np.float32)[:, None] * .84      # dissolves into light below
        big.putalpha(Image.fromarray((np.asarray(big.getchannel("A"), np.float32) * melt).astype(np.uint8)))
        L = linga(600, 1200, .9, rim=gold, k=1.2)
        self.layers = [(stack(back, fl, reflect(back, 1330, .34), light(glow(800, 760, 900, "#ffd27a", .75))), .35),
                       (stack(light(glow(560, 640, 800, "#ffe6a0", .6)), big), .55),
                       (stack(reflect(L, 1400, .3), L, lamp(230, 1090, 1.05), lamp(970, 1130, .9)), .85), (kannappa_back(380, 1490, 1.06, rim=gold, k=1.15), 1.2)]
        self.flames = [(230, 1080, 1.05, 1, .85), (970, 1122, .9, 2, .85)]
        self.embers = (255, 226, 150)
        self.cam = lambda u: (1.14 - .12 * u, 0, -10 + 10 * u)

    # ---------------------------------------------------------------- per frame
    def _place(self, im, depth, z, px, py, size=(W, H)):
        """Affine sample of an oversized layer: the camera zooms and pans, near layers move more."""
        zz = 1 + (z - 1) * (.35 + .65 * depth)
        cx, cy = CW / 2 - px * depth, CH / 2 - py * depth
        w, h = W / zz, H / zz
        x0 = min(max(cx - w / 2, 0), CW - w)
        y0 = min(max(cy - h / 2, 0), CH - h)
        return im.resize(size, Image.BICUBIC if size[0] == W else Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)), (x0, y0, zz)

    def state(self, t, env):
        i = int(t * FPS)
        mouth = "open" if i < len(env) and env[i] > .3 else "closed"
        shut = (t + .9) % 3.3 < .14 or t > getattr(self, "close_at", 9) * self.dur
        return shut, mouth

    def frame(self, t, env):
        u = t / self.dur
        u = u * u * (3 - 2 * u) * .5 + u * .5
        z, px, py = self.cam(u)
        px += 2.2 * math.sin(t * 1.1)
        py += 1.8 * math.sin(t * .8 + 1)
        out, geo = None, {}
        for im, d in self.layers:
            if im is None:
                im = self.alt[self.state(t, env)]
                py2 = py + 3.5 * math.sin(2 * math.pi * t / 3.4)             # breathing
            else:
                py2 = py
            lay, geo[d] = self._place(im, d, z, px, py2)
            if out is None:
                out = Image.new("RGBA", (W, H), (6, 18, 22, 255))
            out.alpha_composite(lay)
            for f in self.flames:
                if abs(f[4] - d) < .12:
                    self._flame(out, f, t, geo[d])
        if getattr(self, "tear", False):
            self._tear(out, t, geo[1])
        for b in self.blazes:
            self._blaze_fx(out, b, t, geo[1])
        self._embers(out, t)
        rgb = out.convert("RGB")
        rgb = self._bloom(rgb)
        fade = min(1, t / .16) if self.name == "shrine" else 1
        if self.name == "shiva" and t < .7:
            rgb = Image.blend(Image.new("RGB", rgb.size, (255, 246, 214)), rgb, (t / .7) ** .7)
        if self.name == "dawn":
            fade = min(1, (self.dur - t) / .8)
            if t < .6:
                rgb = Image.blend(Image.new("RGB", rgb.size, (255, 226, 160)), rgb, (t / .6) ** .7)
        if fade < 1:
            rgb = Image.blend(Image.new("RGB", rgb.size), rgb, max(0, fade))
        return rgb

    @staticmethod
    def _xy(p, geo):
        x0, y0, z = geo
        return (p[0] + PAD - x0) * z, (p[1] + PAD - y0) * z

    def _add(self, out, spr, x, y):
        """Additive light at a point."""
        bx = (int(x - spr.width / 2), int(y - spr.height / 2))
        box = (max(0, bx[0]), max(0, bx[1]), min(W, bx[0] + spr.width), min(H, bx[1] + spr.height))
        if box[0] >= box[2] or box[1] >= box[3]:
            return
        reg = out.crop(box).convert("RGB")
        s = spr.crop((box[0] - bx[0], box[1] - bx[1], box[2] - bx[0], box[3] - bx[1]))
        out.paste(ImageChops.screen(reg, s), box[:2])

    _dots = {}

    @classmethod
    def dot(cls, r, col, k=1.0):
        key = (r, col, round(k, 1))
        if key not in cls._dots:
            y, x = np.mgrid[-r:r + 1, -r:r + 1] / r
            f = np.clip(1 - np.hypot(x, y), 0, 1)[..., None] ** 2.2
            cls._dots[key] = Image.fromarray((f * np.array(col) * round(k, 1)).clip(0, 255).astype(np.uint8))
        return cls._dots[key]

    def _flame(self, out, f, t, geo):
        x, y = self._xy(f, geo)
        s, sd = f[2] * geo[2], f[3] * 2.1
        fl = .5 + .5 * math.sin(t * 11 + sd) * math.sin(t * 7.3 + sd * 2)
        h, sway = 74 * s * (.88 + .2 * fl), 7 * s * math.sin(t * 5 + sd)
        self._add(out, self.dot(int(210 * s), (255, 140, 46), .5 + .2 * fl), x, y - h * .45)
        q = Image.new("RGBA", (int(80 * s), int(120 * s)), (0, 0, 0, 0))
        d, cx, by = ImageDraw.Draw(q), 40 * s, 108 * s
        for w, hh, c in ((17, 1, (255, 138, 32, 235)), (12, .8, (255, 204, 84, 255)), (7, .52, (255, 250, 220, 255))):
            pts = [(cx + a * w * s * math.sin(math.pi * v ** .62) * (1 - v * .25) + sway * v ** 1.6, by - h * hh * v) for a, vs in ((1, np.linspace(0, 1, 16)), (-1, np.linspace(1, 0, 16))) for v in vs]
            d.polygon(pts, fill=c)
        q = q.filter(ImageFilter.GaussianBlur(1.6 * s))
        out.alpha_composite(q, (max(0, int(x - cx)), max(0, int(y - by))))

    def _tear(self, out, t, geo):
        for x, d0 in ((490, .3), (632, 1.2)):
            v = (t - d0) / 2.0
            if v <= 0:
                continue
            v = min(v, 1.0)
            y = 985 + 330 * v ** 1.8
            q = Image.new("RGBA", (60, 460), (0, 0, 0, 0))
            d = ImageDraw.Draw(q)
            ln = int(min(y - 975, 400))
            d.line((30, 430 - ln, 30, 420), fill=(190, 240, 244, 110), width=7)
            d.ellipse((17, 405, 43, 446), fill=(214, 250, 252, 240))
            d.ellipse((22, 412, 30, 424), fill=(255, 255, 255, 255))
            q = q.filter(ImageFilter.GaussianBlur(1.3))
            X, Y = self._xy((x, y), geo)
            out.alpha_composite(q, (int(X - 30), int(max(0, Y - 430))))
            self._add(out, self.dot(80, (120, 220, 230), .5), X, Y)

    def _blaze_fx(self, out, p, t, geo):
        x, y = self._xy(p, geo)
        u = t / self.dur
        self._add(out, self.dot(int(300 + 1500 * u ** 2), (255, 214, 130), .4 + 1.5 * u), x, y)
        ov = Image.new("L", (W // 4, H // 4))
        d = ImageDraw.Draw(ov)
        for k in range(14):
            a = k * 2 * math.pi / 14 + t * .25
            w = .05 + .03 * math.sin(k * 2.3)
            d.polygon([(x / 4, y / 4)] + [(x / 4 + 700 * math.cos(b), y / 4 + 700 * math.sin(b)) for b in (a - w, a + w)], fill=int(150 * u))
        ov = ov.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        out.paste(Image.new("RGB", (W, H), (255, 236, 180)), (0, 0), ov)
        if u > .72:
            out.paste(Image.blend(out.convert("RGB"), Image.new("RGB", (W, H), (255, 246, 214)), min(1, (u - .72) / .26)), (0, 0))

    def _embers(self, out, t):
        rng = np.random.default_rng(12)
        for i in range(34):
            x0, y0, sp, r, ph = rng.random(), rng.random(), rng.uniform(.012, .04), int(rng.integers(5, 15)), rng.uniform(0, 6.3)
            y = (y0 - sp * (t + 20)) % 1 * H
            x = (x0 + .02 * math.sin(t * .7 + ph)) * W
            self._add(out, self.dot(r, self.embers, .4 + .5 * abs(math.sin(t * 1.4 + ph))), x, y)

    _vig = None
    _curve = [round(255 * ((v / 255) * .55 + .45 * (3 * (v / 255) ** 2 - 2 * (v / 255) ** 3)) ** 1.06) for v in range(256)]

    def _bloom(self, rgb):
        sm = rgb.resize((W // 6, H // 6), Image.BOX)
        hi = sm.point(lambda v: max(0, v - 135) * 1.15).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
        rgb = ImageChops.screen(rgb, hi)
        if Shot._vig is None:
            y, x = np.mgrid[0:H // 4, 0:W // 4]
            d = np.hypot((x / (W / 4) - .5) * 1.5, (y / (H / 4) - .5) * 1.25)
            Shot._vig = Image.fromarray((255 * (1 - .62 * np.clip(d - .32, 0, 1) ** 1.2)).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).convert("RGB")
        rgb = rgb.point(Shot._curve * 3)                      # deeper shadows, a little more contrast
        return ImageChops.multiply(rgb, Shot._vig)


# ------------------------------------------------------------------ captions, voices, sound
def caption(frame, text):
    f = ImageFont.truetype(FONT, 60)
    ov = Image.new("L", (W, 260))
    ImageDraw.Draw(ov).multiline_text((W / 2, 130), text, font=f, fill=255, anchor="mm", align="center", spacing=14)
    frame.paste((4, 12, 16), (0, 1383), ov.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.5))))
    frame.paste((255, 255, 255), (0, 1380), ov)
    return frame


def speech():
    out = []
    jobs = [{"scene": s, "index": i, "speaker": w, "text": tx} for i, (s, _, w, tx, _) in enumerate(LINES)]
    au = voice.synthesize(jobs, VOICES, WORK / "voice")
    for i, (s, at, w, _, caps) in enumerate(LINES):
        a = au[(s, i)]
        out.append({"shot": s, "at": at, "dur": a["duration"], "path": a["path"], "caps": caps,
                    "env": [0.0] * int(at * FPS) + voice.envelope(a["path"], FPS)})
    return out


def draw(shot, t, sp):
    ln = next((x for x in sp if x["shot"] == shot.name), None)
    fr = shot.frame(t, ln["env"] if ln else [])
    if ln:
        c = ln["at"]
        for tx, share in ln["caps"]:
            d = ln["dur"] * share
            if c <= t < c + d + (.35 if tx == ln["caps"][-1][0] else 0):
                caption(fr, tx)
            c += d
    return fr


def score(path):
    """Original score in D: tanpura drone, slow strings, a bansuri line, low drum and a bell at the reveal."""
    import scipy.signal as ss
    sr, T = 48000, total()
    n = int(sr * T)
    t = np.arange(n) / sr
    rng = np.random.default_rng(21)
    L = np.zeros(n)
    D = 146.83
    st = {k: start_of(k) for k, _ in SHOTS}

    def add(buf, at, x, k=1.0):
        i = int(at * sr)
        m = min(len(x), n - i)
        if m > 0:
            buf[i:i + m] += x[:m] * k

    def env(d, a, r):
        x = np.ones(int(d * sr))
        na, nr = int(a * sr), int(r * sr)
        x[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
        x[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
        return x

    def pluck(f, d=5.0):
        tt = np.arange(int(d * sr)) / sr
        return sum(np.sin(2 * np.pi * f * h * tt * (1 + .00012 * h)) * np.exp(-tt * (.55 + .16 * h)) * (1 - np.exp(-tt * (9 + 30 / h))) / h ** .85 for h in range(1, 15)) * .12
    for i, at in enumerate(np.arange(0, T, 1.05)):
        add(L, at, pluck((D * .75, D, D, D / 2)[i % 4]), .5)

    def strings(f, d, k):
        tt = np.arange(int(d * sr)) / sr
        x = 0
        for det in (-.0032, .0017, .004, -.0011):
            ph = 2 * np.pi * f * (1 + det) * tt + .10 * np.sin(2 * np.pi * 5.1 * tt + det * 900) * f / 200 + rng.uniform(0, 6)
            x = x + sum(np.sin(h * ph) / h ** 1.55 for h in range(1, 9))
        add(L, k[0], x * env(d, min(1.8, d * .4), min(2.2, d * .5)), k[1])
    s4 = 4 / 3
    for at, d, notes, k in ((0, 9.2, (1, 1.5, 2), .020), (8.4, 5.2, (1, 6 / 5, 1.5, 2.25), .024), (12.6, 6.0, (8 / 9, s4, 5 / 3, 2), .028), (17.2, 3.4, (1, 1.5, 2, 3), .038),
                            (st["shiva"], 8.8, (.5, 1, 1.5, 2, 2.5, 3), .036), (st["dawn"], 5.4, (.5, 1, 1.25, 1.5, 2, 2.5, 4), .030)):
        for q in notes:
            strings(D * q, min(d, T - at), (at, k))

    def flute(notes, at, k=.15):
        fr, am = [], []
        for q, d in notes:
            m = int(d * sr)
            fr.append(np.full(m, D * 2 * q if q else 0.0))
            am.append(np.full(m, 1.0 if q else 0.0) * (1 - .25 * np.linspace(0, 1, m)))
        fr, am = np.concatenate(fr), np.concatenate(am)
        idx = np.where(fr > 0, np.arange(len(fr)), 0)
        fr = fr[np.maximum.accumulate(idx)]
        w = int(.09 * sr)
        fr = np.exp(ss.fftconvolve(np.pad(np.log(fr), w, mode="edge"), np.hanning(w) / np.hanning(w).sum(), "same")[w:-w])
        am = ss.fftconvolve(am, np.hanning(w) / np.hanning(w).sum(), "same")
        tt = np.arange(len(fr)) / sr
        ph = 2 * np.pi * np.cumsum(fr * (1 + .006 * np.sin(2 * np.pi * 5.3 * tt) * np.clip(tt, 0, 1))) / sr
        br = ss.lfilter(*ss.butter(2, [900, 4200], "band", fs=sr), rng.standard_normal(len(fr)))
        x = np.sin(ph) + .34 * np.sin(2 * ph) + .12 * np.sin(3 * ph) + .04 * np.sin(4 * ph) + .16 * br
        add(L, at, x * am, k)
    flute([(1.5, .9), (5 / 3, .35), (1.5, 1.3), (1.25, .5), (9 / 8, .4), (1, 1.7)], .9)
    flute([(6 / 5, .9), (9 / 8, .4), (1, 1.6)], 6.2, .11)
    flute([(1.5, .5), (5 / 3, .4), (2, 1.6), (5 / 3, .5), (1.5, 1.2)], st["shiva"] + 5.6, .13)
    flute([(1.25, .6), (1.5, .6), (5 / 3, .5), (2, 2.4)], st["dawn"] + .9, .15)

    def drum(at, k):
        tt = np.arange(int(2.4 * sr)) / sr
        add(L, at, (np.sin(2 * np.pi * (46 * tt + 5 * (1 - np.exp(-tt * 16)))) * np.exp(-tt * 2.6) + .1 * rng.standard_normal(len(tt)) * np.exp(-tt * 45)), k)
    for at, k in ((st["tears"], .4), (st["sees"], .28), (st["offer"], .4), (st["blaze"], .4), (st["blaze"] + .9, .5), (st["blaze"] + 1.7, .6), (st["shiva"], 1.0), (st["dawn"], .45)):
        drum(at, k)

    def bell(at, f, k):
        tt = np.arange(int(5 * sr)) / sr
        add(L, at, sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * d) for r, a, d in ((1, 1, .9), (2.01, .6, 1.3), (2.74, .45, 1.9), (4.1, .25, 2.8), (5.4, .15, 4))) * np.clip(tt * 400, 0, 1), k)
    bell(.1, 587, .06), bell(st["shiva"] + .05, 440, .15), bell(st["dawn"] + .1, 587, .10), bell(st["dawn"] + 2.6, 880, .05)
    for at in (st["tears"] + 1.9, st["tears"] + 2.8):
        tt = np.arange(int(.5 * sr)) / sr
        add(L, at, np.sin(2 * np.pi * (900 * tt + 700 * tt ** 2)) * np.exp(-tt * 20), .12)
    m = int(1.7 * sr)
    add(L, st["shiva"] - 1.7, ss.lfilter(*ss.butter(2, [300, 3500], "band", fs=sr), rng.standard_normal(m)) * np.linspace(0, 1, m) ** 3, .35)
    wind = ss.lfilter(*ss.butter(2, [160, 620], "band", fs=sr), rng.standard_normal(n)) * (.6 + .4 * np.sin(2 * np.pi * t / 7))
    L += .035 * wind
    ir = [rng.standard_normal(int(3.2 * sr)) * np.exp(-np.arange(int(3.2 * sr)) / sr * 2.1) for _ in range(2)]      # temple echo
    ir = [ss.lfilter(*ss.butter(1, 3200, fs=sr), x) for x in ir]
    st2 = np.stack([L + .75 * ss.fftconvolve(L, x / np.sqrt((x ** 2).sum()), "full")[:n] * .8 for x in ir], 1)
    st2 /= np.abs(st2).max() / .8
    st2 *= np.minimum(1, (T - t) / 1.6)[:, None]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(path)], input=st2.astype(np.float32).tobytes(), check=True)


def mix(sp, music, out, gain=0.0):
    inp, gr, lab = ["-i", str(music)], [], ""
    for i, ln in enumerate(sp, 1):
        ms = int((start_of(ln["shot"]) + ln["at"]) * 1000)
        deep = "bass=g=5:f=130," if ln["shot"] == "shiva" else "bass=g=2:f=140,"
        inp += ["-i", ln["path"]]
        gr.append(f"[{i}:a]aresample=48000,{deep}aecho=0.9:0.5:70|150:0.22|0.12,aformat=channel_layouts=stereo,volume=2.0,adelay={ms}|{ms}[v{i}]")
        lab += f"[v{i}]"
    gr.append(f"{lab}amix=inputs={len(sp)}:normalize=0,apad=whole_dur={total()}[v];[v]asplit=2[k][s];[0:a][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=600[d];"
              f"[d][s]amix=inputs=2:normalize=0,atrim=0:{total()},volume={gain}dB,alimiter=limit=0.84:level=false[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(gr), "-map", "[o]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    if gain == 0.0:                       # one fixed gain to -14 LUFS keeps the quiet parts quiet
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(log.rsplit("I:", 1)[1].split("LUFS")[0])
        mix(sp, music, out, round(-14 - lufs, 2) or .01)


def encode(job):
    name, sp, out = job
    sh = Shot(name)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(round(sh.dur * FPS)):
        p.stdin.write(draw(sh, i / FPS, sp).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    return out


def stills(job):
    name, sp = job
    sh = Shot(name)
    return [draw(sh, sh.dur * f, sp).resize((324, 576), Image.LANCZOS) for f in (.08, .5, .93)]


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    mode, out = sys.argv[1], Path(sys.argv[2])
    names = sys.argv[3].split(",") if len(sys.argv) > 3 else [n for n, _ in SHOTS]
    sp = speech()
    if mode == "join":                    # keep the rendered shots, redo sound and assembly only
        names = []
    with ProcessPoolExecutor(4) as ex:
        if mode == "sheet":
            res = list(ex.map(stills, [(n, sp) for n in names]))
            im = Image.new("RGB", (324 * len(names), 576 * 3))
            for i, col in enumerate(res):
                for j, f in enumerate(col):
                    im.paste(f, (324 * i, 576 * j))
            im.save(out)
            return
        list(ex.map(encode, [(n, sp, str(WORK / f"{n}.mp4")) for n in names]))
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{WORK / n}.mp4'\n" for n, _ in SHOTS))
    score(WORK / "score.wav")
    mix(sp, WORK / "score.wav", WORK / "mix.m4a")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(WORK / "mix.m4a"), "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    main()
