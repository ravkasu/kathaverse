"""Art for the "cinematic" look: warm lamplight against teal moonlight, sculpted figures, soft depth.

Shapes are plain SVG parts. lit() turns each flat part into a rounded, painted-looking form: the part's
own outline is inflated into a height map, and two coloured lights (lamp, moon) are shone on it.
Everything is drawn from scratch for Kathaverse.
"""
from __future__ import annotations

import io
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
W, H = 1080, 1920
PAD = 120                          # drawn beyond the frame so the camera can move
CW, CH = W + 2 * PAD, H + 2 * PAD
LAMP, MOON = (1.0, 0.56, 0.20), (0.16, 0.62, 0.74)


@lru_cache(maxsize=None)
def noise() -> np.ndarray:
    rng = np.random.default_rng(3)
    out = np.zeros((CH, CW), np.float32)
    for cell, amp in ((6, .35), (26, .4), (110, .25)):
        g = Image.fromarray((rng.random((CH // cell + 2, CW // (cell * 2) + 2)) * 255).astype(np.uint8))
        out += amp * np.asarray(g.resize((CW, CH), Image.BICUBIC), np.float32) / 255
    return out - out.mean()


def raster(body: str, defs: str = "") -> Image.Image:
    import resvg_py
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-PAD} {-PAD} {CW} {CH}" width="{CW}" height="{CH}">'
           f"<defs>{defs}</defs>{body}</svg>")
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGBA")


def lit(body: str, r: float = 40, key=LAMP, rim=MOON, k: float = 1.0, m: float = 0.9, amb: float = 0.34,
        side: int = -1, grain: float = 0.10, defs: str = "") -> Image.Image:
    """Shade one flat part. r: roundness in px. side -1: lamp on the left, moon on the right."""
    im = raster(body, defs)
    box = im.getbbox()
    if not box:
        return im
    p = int(r * 2) + 4
    box = (max(0, box[0] - p), max(0, box[1] - p), min(CW, box[2] + p), min(CH, box[3] + p))
    part = im.crop(box)
    a = part.getchannel("A")
    q = 4 if r >= 24 else 2 if r >= 8 else 1
    small = a.resize((max(1, a.width // q), max(1, a.height // q)), Image.BOX)
    h = sum(np.asarray(small.filter(ImageFilter.GaussianBlur(max(.6, r * f / q))), np.float32) / 255 * w
            for f, w in ((1, .6), (.4, .4)))
    gy, gx = np.gradient(h * r / q * 1.7)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)

    def up(x):
        return np.asarray(Image.fromarray(x.astype(np.float32)).resize(part.size, Image.BICUBIC))
    nx, ny, nz = up(-gx * nz), up(-gy * nz), up(nz)
    lamp = np.clip(nx * side * .74 + ny * .22 + nz * .50, 0, 1) ** 1.25
    moon = np.clip(-nx * side * .92 - ny * .30 + nz * .10, 0, 1) ** 1.5
    rgb = np.asarray(part.convert("RGB"), np.float32) / 255
    light = (np.array(key, np.float32) * (lamp * 1.45 * k)[..., None]
             + np.array(rim, np.float32) * (moon * 1.9 * m)[..., None]
             + amb * np.array((.72, .80, 1.0), np.float32))
    n = noise()[box[1]:box[3], box[0]:box[2]]
    out = rgb * light * (1 + grain * 2.2 * n)[..., None]
    out = out + np.array(rim, np.float32) * (moon ** 3 * .22 * m)[..., None]      # wet edge light
    out = 1 - np.exp(-out * 1.55)                                                # soft shoulder, no clipping
    res = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    res.putalpha(a)
    full = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    full.paste(res, box[:2])
    return full


def stack(*parts: Image.Image) -> Image.Image:
    out = parts[0].copy()
    for p in parts[1:]:
        out.alpha_composite(p)
    return out


def soft(im: Image.Image, alpha: float, blur: float) -> Image.Image:
    """Melt a shaded part into what is under it (muscles, collar bones)."""
    im = im.copy()
    a = im.getchannel("A")
    inner = a.resize((CW // 4, CH // 4)).filter(ImageFilter.GaussianBlur(blur / 4)).resize((CW, CH), Image.BILINEAR)
    a = np.minimum(np.asarray(a, np.float32), np.clip(np.asarray(inner, np.float32) * 2 - 255, 0, 255)) * alpha
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def g(tx, ty, s, body, flip=False):
    return f'<g transform="translate({tx} {ty}) scale({-s if flip else s} {s})">{body}</g>'


# ------------------------------------------------------------------------------ shared pieces
def beads(points, r, col="#8a3a1c"):
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>' for x, y in points)


def arc(x0, y0, x1, y1, sag, n):
    t = np.linspace(0, 1, n)
    return list(zip(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))


FACE = ("M-112 -60 C-118 -152 -70 -198 0 -198 C70 -198 118 -152 112 -60 L107 34 C103 78 {j} {c} 0 {c} "
        "C-{j} {c} -103 78 -107 34 Z")


def eye(x, iris, closed, lid, look=(0, 0), wide=1.0):
    s = 1 if x > 0 else -1
    if closed:
        return (f'<path d="M{x-36} -14 Q{x} {14} {x+36} -14 Q{x} 2 {x-36} -14Z" fill="#160b08"/>'
                f'<path d="M{x-32} -34 Q{x} -46 {x+32} -34" stroke="{lid}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    t = -40 * wide
    return (f'<clipPath id="e{x}{t:.0f}"><path d="M{x-36} -12 Q{x-6*s} {t} {x+36} -16 Q{x+4} 12 {x-36} -12Z"/></clipPath>'
            f'<g clip-path="url(#e{x}{t:.0f})"><rect x="{x-40}" y="-60" width="80" height="80" fill="#efe0cc"/>'
            f'<circle cx="{x+look[0]}" cy="{-15+look[1]}" r="17" fill="{iris}"/><circle cx="{x+look[0]}" cy="{-15+look[1]}" r="8.5" fill="#080404"/>'
            f'<rect x="{x-40}" y="-62" width="80" height="35" fill="#20100a" opacity=".38"/>'
            f'<circle cx="{x+look[0]-6}" cy="{-22+look[1]}" r="4.6" fill="#fff"/></g>'
            f'<path d="M{x-37} -11 Q{x-6*s} {t-3} {x+37} -16" stroke="#120806" stroke-width="7.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x-30} -8 Q{x+4} 13 {x+32} -12" stroke="#2a130c" stroke-width="2.5" fill="none" opacity=".6"/>'
            f'<path d="M{x-32} -42 Q{x} {t-16} {x+32} -44" stroke="{lid}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".8"/>')


def mouth(state, lip, w=38, y=92):
    if state == "open":
        return (f'<path d="M{-w} {y} Q0 {y-15} {w} {y} Q0 {y+40} {-w} {y}Z" fill="#33100d"/>'
                f'<path d="M{-w+9} {y-3} Q0 {y-11} {w-9} {y-3} Q0 {y+10} {-w+9} {y-3}Z" fill="#e6d8c6"/>'
                f'<path d="M{-w+8} {y+12} Q0 {y+38} {w-8} {y+12} Q0 {y+25} {-w+8} {y+12}Z" fill="{lip}"/>')
    return (f'<path d="M{-w} {y} Q-12 {y-13} 0 {y-7} Q12 {y-13} {w} {y} Q0 {y+6} {-w} {y}Z" fill="{lip}"/>'
            f'<path d="M{-w+8} {y+4} Q0 {y+24} {w-8} {y+4} Q0 {y+9} {-w+8} {y+4}Z" fill="{lip}" opacity=".85"/>'
            f'<path d="M{-w-3} {y} Q0 {y+7} {w+3} {y}" stroke="#210c08" stroke-width="4" fill="none" stroke-linecap="round"/>')


NOSE = '<path d="M-15 -34 L15 -34 L21 24 Q38 44 24 55 Q0 68 -24 55 Q-38 44 -21 24Z" fill="{s}"/>'
NOSTRIL = ('<path d="M-20 53 Q-12 45 -6 55 M20 53 Q12 45 6 55" stroke="#2a100a" stroke-width="4.5" fill="none" stroke-linecap="round"/>')


# ------------------------------------------------------------------------------ Kannappa
SK, SKD = "#a9633c", "#6b361e"


def kannappa_bust(tx, ty, s, closed=False, mth="closed", side=-1, look=(0, 0), sad=1.0, tears=False):
    L = dict(side=side)
    P = lambda b, flip=False: g(tx, ty, s, b, flip)
    hair_back = '<path d="M-132 40 C-168 -110 -120 -238 0 -240 C120 -238 168 -110 132 40 C150 120 128 190 100 210 L-100 210 C-128 190 -150 120 -132 40Z" fill="#241a1c"/>'
    knot = '<path d="M-62 -222 C-84 -300 -40 -342 6 -336 C62 -330 78 -276 58 -222Z" fill="#2a1e20"/>'
    band = '<path d="M-60 -232 Q0 -208 60 -232 L56 -206 Q0 -184 -56 -206Z" fill="#c8501e"/>'
    feather = ('<path d="M34 -300 Q120 -390 176 -520" stroke="#6a7a3a" stroke-width="6" fill="none"/>'
               '<path d="M120 -400 C96 -500 150 -590 206 -596 C236 -530 210 -430 120 -400Z" fill="#2f8f6a"/>')
    feye = '<ellipse cx="180" cy="-516" rx="30" ry="42" fill="#d8a23a" transform="rotate(24 180 -516)"/>'
    feye2 = '<ellipse cx="183" cy="-522" rx="17" ry="26" fill="#1b4fa0" transform="rotate(24 183 -522)"/>'
    neck = f'<path d="M-66 90 L66 90 L76 250 Q0 300 -76 250Z" fill="{SK}"/>'
    torso = (f'<path d="M-70 208 C-150 246 -300 250 -352 350 C-392 440 -400 640 -404 900 L404 900 C400 640 392 440 352 350 '
             f'C300 250 150 246 70 208 Q0 262 -70 208Z" fill="{SK}"/>')
    chest = (f'<path d="M-250 420 C-220 560 -80 600 -6 540 L-6 330 C-90 300 -220 330 -250 420Z" fill="{SK}"/>'
             f'<path d="M250 420 C220 560 80 600 6 540 L6 330 C90 300 220 330 250 420Z" fill="{SK}"/>')
    collar = f'<path d="M-26 268 Q-140 262 -262 318 Q-140 296 -26 296Z M26 268 Q140 262 262 318 Q140 296 26 296Z" fill="#b8704a"/>'
    strap = '<path d="M-262 262 L-196 246 L262 760 L250 860Z" fill="#7a3f1c"/>'
    ears = f'<ellipse cx="-114" cy="-2" rx="22" ry="40" fill="{SK}"/><ellipse cx="114" cy="-2" rx="22" ry="40" fill="{SK}"/>'
    rings = '<circle cx="-118" cy="50" r="13" fill="#d8a23a"/><circle cx="118" cy="50" r="13" fill="#d8a23a"/>'
    head = f'<path d="{FACE.format(j=62, c=156)}" fill="{SK}"/>'
    hairline = ('<path d="M-122 -30 C-134 -150 -86 -224 0 -224 C86 -224 134 -150 122 -30 C116 -78 104 -112 76 -134 '
                'C40 -150 -30 -152 -70 -132 C-104 -112 -116 -78 -122 -30Z" fill="#251b1d"/>')
    strands = '<path d="M-112 -40 C-136 40 -128 110 -146 170 C-110 130 -104 50 -100 -20Z M112 -40 C136 40 128 110 146 170 C110 130 104 50 100 -20Z" fill="#251b1d"/>'
    b = 16 * sad
    brows = (f'<path d="M-92 {-64+b*.5:.0f} Q-62 {-86-b*.2:.0f} -20 {-68-b:.0f} L-20 {-56-b:.0f} Q-58 {-68:.0f} -92 {-64+b*.5:.0f}Z '
             f'M92 {-64+b*.5:.0f} Q62 {-86-b*.2:.0f} 20 {-68-b:.0f} L20 {-56-b:.0f} Q58 {-68:.0f} 92 {-64+b*.5:.0f}Z" fill="#1a1012"/>')
    beard = ('<path d="M-104 34 C-102 84 -66 158 0 160 C66 158 102 84 104 34 C92 86 60 128 0 130 C-60 128 -92 86 -104 34Z" fill="#2a1a16" opacity=".55"/>'
             '<path d="M-44 80 Q-20 64 0 70 Q20 64 44 80 Q20 76 0 80 Q-20 76 -44 80Z" fill="#241512" opacity=".8"/>')
    mark = '<path d="M-7 -128 Q0 -150 7 -128 L5 -88 Q0 -82 -5 -88Z" fill="#c8371e"/>'
    tear = ('<path d="M-60 6 Q-68 60 -58 108" stroke="#d8f4f6" stroke-width="5" fill="none" stroke-linecap="round" opacity=".4"/><ellipse cx="-58" cy="110" rx="5.5" ry="8" fill="#eafcff"/>'
            '<path d="M-78 -3 Q-52 12 -26 -5 M26 -5 Q52 12 78 -3" stroke="#eafcff" stroke-width="4.5" fill="none" opacity=".75"/>' if tears else "")
    neckl = beads(arc(-120, 250, 120, 250, 92, 15), 13, "#c9a26a") + beads(arc(-150, 262, 150, 262, 178, 19), 12, "#8f2f1c")
    return stack(lit(P(hair_back), 40 * s, m=.8, **L), lit(P(knot), 34 * s, **L), lit(P(band), 12 * s, **L),
                 lit(P(feather), 12 * s, **L), lit(P(feye), 8 * s, **L), lit(P(feye2), 6 * s, **L),
                 lit(P(neck), 44 * s, k=.55, amb=.24, **L), lit(P(torso), 90 * s, **L), soft(lit(P(chest), 60 * s, k=.95, m=.6, **L), .7, 20 * s),
                 soft(lit(P(collar), 14 * s, **L), .45, 9 * s), lit(P(strap), 14 * s, **L), lit(P(neckl), 10 * s, **L),
                 lit(P(ears), 14 * s, **L), lit(P(rings), 7 * s, **L), lit(P(head), 62 * s, **L), 
                 soft(lit(P(beard), 20 * s, **L), .8, 5 * s), lit(P(NOSE.format(s=SK)), 15 * s, k=1.05, m=.55, amb=.36, **L),
                 raster(P(NOSTRIL + brows + mark + eye(-52, "#4a2412", closed, SKD, look) + eye(52, "#4a2412", closed, SKD, look)
                          + mouth(mth, "#8a4030") + tear)),
                 lit(P(hairline), 22 * s, **L), lit(P(strands), 12 * s, **L))


def kannappa_back(tx, ty, s, key=LAMP, rim=MOON, side=1, k=1.0):
    """Kneeling, seen from behind, hands joined in front (hidden): the quiet devotion pose."""
    L = dict(side=side, key=key, rim=rim, k=k)
    P = lambda b: g(tx, ty, s, b)
    return stack(
        raster(P('<ellipse cx="0" cy="452" rx="300" ry="34" fill="#02090c" opacity=".55"/>')),
        lit(P('<path d="M-200 440 C-250 380 -200 300 -120 290 L120 290 C200 300 250 380 200 440 Q0 474 -200 440Z" fill="#9a3f22"/>'), 50 * s, **L),
        lit(P(f'<path d="M-196 452 Q-150 404 -84 424 Q-60 446 -84 462 Q-150 474 -196 452Z M196 452 Q150 404 84 424 Q60 446 84 462 Q150 474 196 452Z" fill="{SK}"/>'), 16 * s, **L),
        lit(P(f'<path d="M-60 -40 C-120 -26 -186 -22 -200 40 C-206 130 -150 210 -128 306 L128 306 C150 210 206 130 200 40 C186 -22 120 -26 60 -40Z" fill="{SK}"/>'), 62 * s, **L),
        lit(P(f'<path d="M-196 20 C-246 70 -262 160 -214 214 C-180 236 -140 214 -128 188 C-172 160 -168 90 -150 40Z M196 20 C246 70 262 160 214 214 C180 236 140 214 128 188 C172 160 168 90 150 40Z" fill="{SK}"/>'), 26 * s, **L),
        lit(P('<path d="M-8 40 L8 40 L6 280 L-6 280Z" fill="#7a4026"/>'), 6 * s, k=.4, m=.4, side=side),
        lit(P('<path d="M-142 286 L142 286 L150 330 Q0 356 -150 330Z" fill="#c8862e"/>'), 14 * s, **L),
        lit(P('<path d="M118 -46 L160 -26 L-120 292 L-146 262Z" fill="#7a3f1c"/>'), 12 * s, **L),
        lit(P('<path d="M66 -120 L132 -92 L30 196 L-36 170Z" fill="#8a5226"/>'), 22 * s, **L),
        lit(P('<path d="M80 -116 L92 -210 L104 -112Z M104 -106 L128 -206 L122 -98Z" fill="#d9cdb0"/>'), 5 * s, **L),
        lit(P(f'<path d="M-44 -90 L44 -90 L56 -24 Q0 6 -56 -24Z" fill="{SK}"/>'), 24 * s, **L),
        lit(P('<path d="M-90 -170 C-94 -260 -46 -296 0 -296 C46 -296 94 -260 90 -170 C92 -110 62 -62 40 -44 Q0 -22 -40 -44 C-62 -62 -92 -110 -90 -170Z" fill="#2a1f21"/>'), 36 * s, **L),
        lit(P('<path d="M-46 -284 C-60 -340 -28 -368 4 -366 C44 -362 56 -326 42 -284Z" fill="#2a1f21"/>'), 22 * s, **L),
        lit(P('<path d="M-46 -292 Q0 -272 44 -292 L42 -270 Q0 -252 -42 -270Z" fill="#c8501e"/>'), 8 * s, **L),
        lit(P('<path d="M20 -350 Q70 -400 96 -470 C130 -430 110 -380 26 -340Z" fill="#2f8f6a"/>'), 10 * s, **L))


# ------------------------------------------------------------------------------ Shiva
SH, SHD = "#7f9bd0", "#3e5590"


def shiva(tx, ty, s, closed=False, mth="closed", side=-1, key=LAMP, rim=MOON, k=1.0, m=1.0, bless=True):
    L = dict(side=side, key=key, rim=rim, k=k, m=m)
    P = lambda b: g(tx, ty, s, b)
    Hd = lambda b: g(tx, ty + 34 * s, s * 1.24, b)          # the head, a little larger than life
    hair_b = ('<path d="M-126 -60 C-170 60 -150 170 -232 280 C-300 380 -262 470 -300 560 C-210 520 -190 420 -150 330 L150 330 '
              'C190 420 210 520 300 560 C262 470 300 380 232 280 C150 170 170 60 126 -60Z" fill="#2c2430"/>')
    locks = "".join(f'<path d="M{x} 60 C{x*1.35:.0f} 190 {x*1.2:.0f} 300 {x*1.75:.0f} {e} C{x*1.25:.0f} 380 {x*.95:.0f} 220 {x*.86:.0f} 60Z" fill="#33293a"/>'
                    for x, e in ((-128, 520), (128, 540), (-150, 430), (150, 420)))
    bun = '<path d="M-84 -196 C-120 -300 -70 -384 0 -388 C70 -384 120 -300 84 -196Z" fill="#342a3a"/>'
    coil = ('<path d="M-88 -236 Q0 -196 88 -236 L92 -270 Q0 -232 -92 -270Z M-84 -304 Q0 -270 84 -304 L70 -336 Q0 -306 -70 -336Z" fill="#40344a"/>')
    crescent = '<path d="M58 -300 A62 62 0 1 0 150 -372 A50 50 0 1 1 58 -300Z" fill="#fff2cf"/>'
    neck = f'<path d="M-68 90 L68 90 L84 270 Q0 320 -84 270Z" fill="{SH}"/>'
    torso = (f'<path d="M-72 214 C-160 252 -330 250 -392 356 C-420 420 -330 560 -262 640 C-232 760 -214 900 -206 1010 L206 1010 '
             f'C214 900 232 760 262 640 C330 560 420 420 392 356 C330 250 160 252 72 214 Q0 270 -72 214Z" fill="{SH}"/>')
    pecs = (f'<path d="M-268 440 C-250 570 -90 604 -5 540 L-5 330 C-100 300 -240 330 -268 440Z M268 440 C250 570 90 604 5 540 L5 330 C100 300 240 330 268 440Z" fill="{SH}"/>')
    abs_ = "".join(f'<rect x="{x}" y="{y}" width="92" height="82" rx="30" fill="{SH}"/>' for x in (-98, 6) for y in (612, 706, 800))
    arm_l = (f'<path d="M-388 344 C-450 400 -470 560 -452 690 C-440 760 -380 770 -356 712 C-330 600 -300 480 -300 400Z" fill="{SH}"/>')
    # his left arm (screen right) hangs down holding the trident
    arm_r = (f'<path d="M388 344 C450 400 476 540 478 660 C480 730 420 750 392 696 C350 600 306 490 300 400Z" fill="{SH}"/>')
    fore_r = f'<path d="M400 640 C392 560 420 520 452 500 L512 540 C520 600 496 690 470 726 C440 740 408 700 400 640Z" fill="{SH}"/>'
    fist = f'<path d="M436 440 Q490 414 540 442 L546 520 Q494 552 438 524Z" fill="{SH}"/>'
    knuck = "".join(f'<rect x="{438}" y="{y}" width="104" height="22" rx="11" fill="#8ba6d8"/>' for y in (444, 468, 492))
    # blessing hand (abhaya mudra) on screen left
    fore_l = f'<path d="M-456 700 C-476 600 -436 480 -402 392 L-318 402 C-330 520 -352 640 -360 716 C-390 770 -440 760 -456 700Z" fill="{SH}"/>'
    palm = f'<path d="M-424 300 Q-432 390 -400 420 L-322 424 Q-288 390 -292 296 Q-356 270 -424 300Z" fill="{SH}"/>'
    fingers = "".join(f'<rect x="{x}" y="{y}" width="31" height="{h}" rx="15.5" fill="{SH}"/>'
                      for x, y, h in ((-426, 196, 136), (-392, 170, 160), (-358, 176, 154), (-324, 204, 124)))
    thumb = f'<path d="M-306 370 C-262 350 -248 306 -250 280 C-274 268 -290 300 -308 326Z" fill="{SH}"/>'
    palmline = '<path d="M-410 340 Q-360 330 -312 352 M-404 366 Q-364 352 -330 400" stroke="#4a639c" stroke-width="4" fill="none" opacity=".6"/><circle cx="-358" cy="368" r="13" fill="#c8371e" opacity=".85"/>'
    staff = '<rect x="478" y="-250" width="22" height="1700" rx="9" fill="#d89a34"/>'
    tri = ('<path d="M489 -470 C516 -410 512 -330 504 -262 L474 -262 C466 -330 462 -410 489 -470Z M388 -420 C376 -300 430 -262 489 -262 C548 -262 602 -300 590 -420 '
           'C622 -340 616 -214 489 -214 C362 -214 356 -340 388 -420Z" fill="#e2a63c"/><rect x="462" y="-222" width="54" height="26" rx="10" fill="#c07a22"/>')
    skin = '<path d="M-216 900 Q0 960 216 900 L250 1500 L-250 1500Z" fill="#cf7a2c"/>'
    stripes = "".join(f'<path d="M{x} {y} q{d} 26 {d*1.5:.0f} 66 q{-d*.2:.0f} -34 {-d} -58Z" fill="#23130c"/>'
                      for x, y, d in ((-190, 930, 40), (-110, 950, 30), (-30, 956, 24), (60, 954, -24), (140, 944, -34), (200, 926, -40)))
    snake = '<path d="M-96 214 C-130 300 -40 336 20 322 C90 306 120 262 98 206" stroke="#3f8f76" stroke-width="34" fill="none" stroke-linecap="round"/>'
    snake_h = ('<path d="M98 214 C100 150 140 120 172 130 C200 142 196 178 170 190 C150 198 132 204 124 232Z" fill="#48a084"/>')
    snake_e = '<circle cx="172" cy="152" r="5.5" fill="#1a0c06"/>'
    rud = beads(arc(-168, 268, 168, 268, 300, 27), 17) + beads(arc(-130, 262, 130, 262, 190, 19), 14, "#9c4722")
    ears = f'<ellipse cx="-114" cy="-2" rx="21" ry="42" fill="{SH}"/><ellipse cx="114" cy="-2" rx="21" ry="42" fill="{SH}"/>'
    rings = '<circle cx="-118" cy="56" r="17" fill="#e2a63c"/><circle cx="118" cy="56" r="17" fill="#e2a63c"/>'
    head = f'<path d="{FACE.format(j=54, c=160)}" fill="{SH}"/>'
    hairline = ('<path d="M-122 -20 C-136 -150 -90 -232 0 -232 C90 -232 136 -150 122 -20 C116 -84 100 -124 66 -146 '
                'Q0 -178 -66 -146 C-100 -124 -116 -84 -122 -20Z" fill="#342a3a"/>')
    ash = "".join(f'<path d="M-66 {y} Q0 {y-11} 66 {y} L64 {y+10} Q0 {y} -64 {y+10}Z" fill="#efe9dc"/>' for y in (-128, -109, -90))
    third = '<path d="M0 -140 Q20 -106 0 -74 Q-20 -106 0 -140Z" fill="#c8371e"/><path d="M0 -126 Q9 -106 0 -88 Q-9 -106 0 -126Z" fill="#ffd27a"/>'
    brows = ('<path d="M-94 -56 Q-60 -84 -18 -60 L-20 -49 Q-58 -66 -94 -56Z M94 -56 Q60 -84 18 -60 L20 -49 Q58 -66 94 -56Z" fill="#1c1626"/>')
    parts = [lit(Hd(hair_b), 40 * s, **L), lit(Hd(locks), 14 * s, **L), lit(Hd(bun), 40 * s, **L), lit(Hd(coil), 12 * s, **L),
             raster(Hd(crescent)), lit(P(staff), 8 * s, **L), lit(P(tri), 9 * s, **L),
             lit(P(arm_l), 40 * s, **L), lit(P(arm_r), 40 * s, **L), lit(P(neck), 44 * s, side=side, key=key, rim=rim, k=k * .55, m=m, amb=.26),
             lit(P(torso), 100 * s, **L), soft(lit(P(pecs), 52 * s, side=side, key=key, rim=rim, k=k * 1.0, m=m * .8), .85, 16 * s), soft(lit(P(abs_), 22 * s, side=side, key=key, rim=rim, k=k * .8, m=m * .5, amb=.32), .6, 12 * s),
             lit(P(skin), 40 * s, **L), lit(P(stripes), 6 * s, **L), lit(P(rud), 12 * s, **L), lit(P(snake), 15 * s, **L), lit(P(snake_h), 12 * s, **L), raster(P(snake_e)),
             lit(P(fore_r), 28 * s, **L), lit(P(fist), 26 * s, **L), lit(P(knuck), 9 * s, **L)]
    if bless:
        parts += [lit(P(fore_l), 30 * s, **L), lit(P(thumb), 13 * s, **L)]
        parts += [lit(P(f), 11 * s, **L) for f in fingers.replace("/>", "/>|").split("|") if f]
        parts += [lit(P(palm), 26 * s, **L), raster(P(palmline))]
    parts += [lit(Hd(ears), 14 * s, **L), lit(Hd(rings), 8 * s, **L), lit(Hd(head), 62 * s, **L),
              lit(Hd(NOSE.format(s=SH)), 15 * s, side=side, key=key, rim=rim, k=k * 1.05, m=m * .6, amb=.36),
              raster(Hd(NOSTRIL + brows + ash + third + eye(-52, "#3a2210", closed, SHD, wide=.86) + eye(52, "#3a2210", closed, SHD, wide=.86) + mouth(mth, "#5a5f9e", 36))),
              lit(Hd(hairline), 22 * s, **L)]
    return stack(*parts)


# ------------------------------------------------------------------------------ temple
def pillar(x, w, base, top=-140, tone="#4c747b"):
    """A South Indian stone pillar: square blocks, a sixteen-sided waist, a bracket capital."""
    out, y = [], top
    for h, ww in ((150, 1.55), (60, 1.25), (50, 1.0), (210, .8), (56, 1.12), (150, 1.0), (56, 1.14), (300, .82), (56, 1.12)):
        out.append((x - w * ww / 2, y, w * ww, h - 5, 16 if ww > 1.1 else 8))
        y += h
    out.append((x - w * .52, y, w * 1.04, max(40, base - y - 70), 6))
    out.append((x - w * .74, base - 72, w * 1.48, 72, 10))
    return [f'<rect x="{a:.0f}" y="{b:.0f}" width="{c:.0f}" height="{d:.0f}" rx="{r}" fill="{tone}"/>' for a, b, c, d, r in out]


def lit_pillar(x, w, base, tone="#4c747b", **kw):
    ps = pillar(x, w, base, tone=tone)
    return stack(*(lit(p, w * .17, grain=.22, **kw) for p in ps))


def glow(cx, cy, r, col, a):
    return (f'<radialGradient id="gl{cx}{cy}{r}"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/>'
            f'<stop offset=".45" stop-color="{col}" stop-opacity="{a*.36}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>',
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gl{cx}{cy}{r})"/>')


def linga(tx, ty, s, side=-1, tear=0.0, k=1.0, key=LAMP, rim=MOON, flowers=True):
    L = dict(side=side, k=k, key=key, rim=rim)
    P = lambda b: g(tx, ty, s, b)
    stone = '<path d="M-150 40 L-150 -230 C-150 -350 -80 -400 0 -400 C80 -400 150 -350 150 -230 L150 40Z" fill="#3f474c"/>'
    ped = [('<path d="M-172 80 L172 80 L190 230 L-190 230Z" fill="#30393e"/>', 30),
           ('<path d="M-270 40 Q0 0 270 40 L262 92 Q0 130 -262 92Z" fill="#465056"/>', 22),
           ('<path d="M240 48 L430 40 L436 84 L240 96Z" fill="#465056"/>', 12),
           ('<path d="M-196 100 Q0 134 196 100 L176 160 Q0 186 -176 160Z" fill="#3b454b"/>', 20),
           ('<path d="M-264 160 Q0 200 264 160 L276 224 Q0 262 -276 224Z" fill="#465056"/>', 20)]
    ash = "".join(f'<path d="M-104 {y} Q0 {y+24} 104 {y} L104 {y+17} Q0 {y+41} -104 {y+17}Z" fill="#efe6d4"/>' for y in (-236, -200, -164))
    third = '<path d="M0 -254 Q26 -196 0 -122 Q-26 -196 0 -254Z" fill="#d0401e"/>'
    parts = [lit(P(b), r * s, grain=.2, **L) for b, r in ped]
    parts += [lit(P(stone), 74 * s, grain=.26, side=side, k=k * 1.25, m=1.1, key=key, rim=rim), lit(P(ash), 5 * s, amb=.42, **L), lit(P(third), 7 * s, amb=.42, **L)]
    if flowers:
        rng, fl = np.random.default_rng(5), []
        for i, x in enumerate(np.linspace(-226, 226, 13)):
            y, c, rr = 46 - 26 * (1 - (x / 250) ** 2) + rng.uniform(-4, 8), ("#f08a24", "#fff1dc")[i % 2], 19
            fl.append("".join(f'<circle cx="{x+rr*.62*np.cos(a):.1f}" cy="{y+rr*.62*np.sin(a):.1f}" r="{rr*.56:.1f}" fill="{c}"/>' for a in np.arange(0, 6.2, 1.05))
                      + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr*.4:.1f}" fill="{"#c85a14" if i%2==0 else "#ffcf5a"}"/>')
        parts.append(lit(P("".join(fl)), 8 * s, amb=.45, **L))
    return stack(*parts)


def lamp(tx, ty, s, side=0, key=LAMP):
    """Standing brass lamp (kuthuvilakku style). The flame itself is animated by the renderer."""
    P = lambda b: g(tx, ty, s, b)
    brass = [('<path d="M-70 300 Q0 270 70 300 L84 330 Q0 350 -84 330Z" fill="#d89a34"/>', 12), ('<rect x="-13" y="20" width="26" height="276" rx="8" fill="#d89a34"/>', 8),
             ('<ellipse cx="0" cy="90" rx="27" ry="17" fill="#e2a63c"/><ellipse cx="0" cy="190" rx="31" ry="19" fill="#e2a63c"/>', 9),
             ('<path d="M-82 -6 Q0 22 82 -6 Q66 44 0 46 Q-66 44 -82 -6Z" fill="#e2a63c"/>', 12)]
    return stack(*(lit(P(b), r * s, side=-1, k=1.25, amb=.45) for b, r in brass))
