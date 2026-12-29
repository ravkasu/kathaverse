"""Grown-up, sculpted figures for the cinematic look, written as ordinary Kathaverse SVG characters.

    python tools/kathaverse/cinematic_cast.py          # writes characters/c-*.svg and their manifest entries

Every figure is built by figure() from plain shapes; the renderer's "cinematic" look rounds and lights them.
To add someone, add one line to CAST (keep the c- prefix) and run this again. Draw every deity with respect.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "channels/kathaverse"
GOLD, GOLD2 = "#e2a63c", "#b87a1e"


def limb(points, w, col):
    d = f"M{points[0][0]} {points[0][1]} Q{points[1][0]} {points[1][1]} {points[2][0]} {points[2][1]}"
    return f'<path d="{d}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'


def beads(x, y, sag, n, r, col):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(f'<circle cx="{-x + 2 * x * t:.0f}" cy="{y + sag * 4 * t * (1 - t):.0f}" r="{r}" fill="{col}"/>')
    return "<g>" + "".join(out) + "</g>"


def eyes(iris, lid, female):
    lash = 9 if female else 7.5
    op, cl = [], []
    for x in (-52, 52):
        s = 1 if x > 0 else -1
        c = f"ec{x + 60}"
        op.append(f'<clipPath id="{c}"><path d="M{x-36} -12 Q{x-6*s} -38 {x+36} -16 Q{x+4} 12 {x-36} -12Z"/></clipPath>'
                  f'<g clip-path="url(#{c})"><rect x="{x-40}" y="-60" width="80" height="80" fill="#f0e2d0"/><circle cx="{x}" cy="-14" r="17" fill="{iris}"/>'
                  f'<circle cx="{x}" cy="-14" r="8.5" fill="#080404"/><rect x="{x-40}" y="-62" width="80" height="35" fill="#20100a" opacity=".35"/>'
                  f'<circle cx="{x-6}" cy="-21" r="4.8" fill="#fff"/></g>'
                  f'<path d="M{x-37} -11 Q{x-6*s} -41 {x+37} -16{f" L{x+46*s} -26" if female and s > 0 else ""}" stroke="#120806" stroke-width="{lash}" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{x-32} -40 Q{x} -54 {x+32} -42" stroke="{lid}" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>')
        cl.append(f'<path d="M{x-36} -14 Q{x} 14 {x+36} -14 Q{x} 2 {x-36} -14Z" fill="#160b08"/>'
                  f'<path d="M{x-32} -36 Q{x} -48 {x+32} -36" stroke="{lid}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return f'<g id="eyes-open">{"".join(op)}</g><g id="eyes-closed">{"".join(cl)}</g>'


def mouth(lip, y=92, w=36):
    return (f'<g id="mouth-open"><path d="M{-w} {y} Q0 {y-15} {w} {y} Q0 {y+40} {-w} {y}Z" fill="#33100d"/><path d="M{-w+9} {y-3} Q0 {y-11} {w-9} {y-3} Q0 {y+10} {-w+9} {y-3}Z" fill="#e6d8c6"/>'
            f'<path d="M{-w+8} {y+12} Q0 {y+38} {w-8} {y+12} Q0 {y+25} {-w+8} {y+12}Z" fill="{lip}"/></g>'
            f'<g id="mouth-closed"><path d="M{-w} {y} Q-12 {y-13} 0 {y-7} Q12 {y-13} {w} {y} Q0 {y+6} {-w} {y}Z" fill="{lip}"/>'
            f'<path d="M{-w+8} {y+4} Q0 {y+24} {w-8} {y+4} Q0 {y+9} {-w+8} {y+4}Z" fill="{lip}"/><path d="M{-w-3} {y-1} Q0 {y+7} {w+3} {y-1}" stroke="#210c08" stroke-width="4" fill="none" stroke-linecap="round"/></g>')


def hand_up(x, y, skin, s=1):
    """Open palm facing us (blessing)."""
    f = "".join(f'<rect x="{x + s * dx - 14}" y="{y - h}" width="28" height="{h}" rx="14" fill="{skin}"/>' for dx, h in ((-45, 128), (-15, 152), (15, 146), (45, 116)))
    return (f + f'<path d="M{x-60} {y-44} Q{x-64} {y+40} {x-36} {y+66} L{x+36} {y+66} Q{x+64} {y+40} {x+60} {y-44} Q{x} {y-66} {x-60} {y-44}Z" fill="{skin}"/>'
            + f'<path d="M{x + s*50} {y+30} Q{x + s*104} {y-4} {x + s*100} {y-52} Q{x + s*76} {y-58} {x + s*52} {y-18}Z" fill="{skin}"/>'
            + f'<circle cx="{x}" cy="{y+6}" r="13" fill="#c8371e" opacity=".8"/>')


def side_head(s, skin, beard):
    """One of Brahma's other faces, looking to the side, eyes closed in prayer."""
    return (f'<g transform="translate({s*128} 6) scale({s*.86} .86)">'
            f'<path d="M-96 -150 C-30 -206 62 -186 84 -110 C96 -78 92 -52 98 -34 L120 14 Q118 28 98 28 L94 62 Q90 104 40 120 L-60 110Z" fill="{skin}"/>'
            f'<path d="M-40 20 C0 60 50 58 92 56 C96 120 70 200 20 236 C-30 200 -56 110 -40 20Z" fill="{beard}"/>'
            f'<path d="M-100 -60 C-110 -190 -30 -222 30 -206 C74 -194 92 -150 90 -118 Q20 -150 -20 -110 Q-50 -70 -52 10Z" fill="#cfc6ba"/>'
            f'<path d="M-90 -150 Q0 -214 88 -146 L84 -214 L52 -200 L26 -290 L-4 -206 L-46 -262 L-86 -200Z" fill="{GOLD}"/>'
            '<g id="face-raw" opacity="1"><path d="M36 -28 Q58 -14 82 -30" stroke="#160b08" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M30 -66 Q58 -84 88 -66" stroke="#e4dccf" stroke-width="10" fill="none" stroke-linecap="round"/></g></g>')


def back_arms(sh, skin):
    """The second pair of arms of a four-armed deity: palm-leaf book on one side, prayer beads on the other."""
    o = [limb(((-sh+40, 330), (-sh-150, 420), (-sh-128, 190)), 56, skin), limb(((sh-40, 330), (sh+150, 420), (sh+128, 190)), 56, skin)]
    x = -sh - 128
    o.append(f'<path d="M{x-92} 60 L{x+86} 34 L{x+96} 104 L{x-82} 130Z" fill="#c89a5a"/><path d="M{x-88} 84 L{x+90} 58 L{x+92} 74 L{x-86} 100Z" fill="#f2e2ba"/><path d="M{x-6} 44 L{x+10} 42 L{x+20} 118 L{x+4} 120Z" fill="#b8202e"/>')
    o.append(f'<path d="M{x-38} 190 Q{x-46} 120 {x} 112 Q{x+46} 120 {x+38} 190 Q{x} 214 {x-38} 190Z" fill="{skin}"/>')
    x = sh + 128
    o.append("<g>" + "".join(f'<circle cx="{x + 44*math.sin(i/14*6.283):.0f}" cy="{216 - 92*math.cos(i/14*6.283):.0f}" r="12" fill="{"#f4ecd8" if i % 2 else "#d8b070"}"/>' for i in range(14)) + "</g>")
    o.append(f'<path d="M{x-36} 192 Q{x-44} 118 {x} 104 Q{x+44} 118 {x+36} 192 Q{x} 214 {x-36} 192Z" fill="{skin}"/>')
    return "".join(o)


def veena():
    """The veena across the lap: big gourd, long fretted neck, small gourd, strings."""
    frets = "".join(f'<rect x="{-60+i*46}" y="-26" width="9" height="52" rx="4" fill="#f0d080"/>' for i in range(11))
    return ('<g transform="translate(-20 640) rotate(-27)">'
            '<path d="M350 20 C300 60 306 170 390 176 C474 170 480 60 430 20Z" fill="#c8762c"/>'
            '<path d="M-150 -34 L520 -24 L520 24 L-150 34Z" fill="#8a4a20"/><path d="M-140 -24 L510 -16 L510 -4 L-140 -8Z" fill="#c88a48"/>'
            '<path d="M-400 0 C-400 -120 -300 -150 -230 -146 C-160 -140 -120 -70 -110 0 C-120 70 -160 140 -230 146 C-300 150 -400 120 -400 0Z" fill="#b8642a"/>'
            '<ellipse cx="-250" cy="0" rx="96" ry="104" fill="#d8924a"/><circle cx="-214" cy="-62" r="15" fill="#5a2a10"/><circle cx="-214" cy="62" r="15" fill="#5a2a10"/><rect x="-286" y="-44" width="20" height="88" rx="6" fill="#f0e2c0"/>'
            f'{frets}<path d="M516 -26 C600 -40 640 10 600 50 C576 70 548 50 560 28 L516 26Z" fill="{GOLD}"/>'
            + "".join(f'<circle cx="{540+i*22}" cy="{-44+i*6}" r="11" fill="{GOLD2}"/>' for i in range(3))
            + '<g id="face-raw" opacity="1"><path d="M-276 -18 L520 -14 M-276 -6 L520 -5 M-276 6 L520 5 M-276 18 L520 14" stroke="#fff4d0" stroke-width="3" fill="none"/></g></g>')


def figure(note, skin="#a9633c", lid="#6b361e", lip="#8a4030", iris="#4a2412", hair="#241a1c", female=False, child=False,
           cloth="#d8cdb8", cloth2="#c8862e", top=None, crown=False, bun=False, beard=None, mark="bindi", pose="down",
           holds=None, garland=None, jewels=True, snake=False, moon=False, shawl=None, faces=False, arms4=False):
    sh = 226 if female else 292
    hip = 200 if female else 190
    k = .80 if child else 1.0                           # children: smaller body under the same head
    o = []
    if faces:
        o += [side_head(s, skin, beard) for s in (-1, 1)]
    # hair behind
    if female or snake:
        o.append(f'<path d="M-128 -40 C-176 90 -160 330 -196 520 C-120 560 -60 470 -40 330 L40 330 C60 470 120 560 196 520 C160 330 176 90 128 -40Z" fill="{hair}"/>')
    else:
        o.append(f'<path d="M-126 -50 C-146 60 -140 150 -112 200 L112 200 C140 150 146 60 126 -50Z" fill="{hair}"/>')
    if bun:
        o.append(f'<path d="M-76 -190 C-112 -290 -66 -368 0 -372 C66 -368 112 -290 76 -190Z" fill="{hair}"/>')
        o.append(f'<path d="M-80 -232 Q0 -194 80 -232 L84 -262 Q0 -226 -84 -262Z" fill="{cloth2 if not snake else hair}"/>')
    body = []
    B = body.append
    if arms4:
        B(back_arms(sh, skin))
    # feet, lower garment
    B(f'<path d="M-130 1500 Q-150 1446 -84 1436 Q-34 1446 -34 1500Z" fill="{skin}"/>')
    B(f'<path d="M130 1500 Q150 1446 84 1436 Q34 1446 34 1500Z" fill="{skin}"/>')
    B(f'<path d="M{-hip+22} 780 C{-hip-40} 960 {-hip-46} 1240 {-hip-60} 1460 Q0 1500 {hip+60} 1460 C{hip+46} 1240 {hip+40} 960 {hip-22} 780Z" fill="{cloth}"/>')
    for x, d in ((-104, -34), (-46, -14), (46, 14), (104, 34)):                        # folds as soft ridges
        B(f'<path d="M{x-13} 820 L{x+13} 820 L{x+d+20} 1462 L{x+d-20} 1466Z" fill="{cloth}"/>')
    B(f'<path d="M{-hip-60} 1428 Q0 1470 {hip+60} 1428 L{hip+62} 1462 Q0 1502 {-hip-62} 1462Z" fill="{cloth2}"/>')
    # torso
    waist = 138 if female else 172
    B(f'<path d="M-64 214 C-120 246 {-sh+30} 246 {-sh} 330 C{-sh+6} 480 {-waist-20} 600 {-waist} 690 Q{-hip} 760 {-hip+14} 810 L{hip-14} 810 Q{hip} 760 {waist} 690 '
      f'C{waist+20} 600 {sh-6} 480 {sh} 330 C{sh-30} 246 120 246 64 214 Q0 262 -64 214Z" fill="{skin}"/>')
    if top:
        B(f'<path d="M-92 262 C-140 264 {-sh+24} 268 {-sh+4} 344 C{-sh+16} 430 {-waist-22} 520 {-waist-12} 580 Q0 620 {waist+12} 580 C{waist+22} 520 {sh-16} 430 {sh-4} 344 C{sh-24} 268 140 264 92 262 Q0 400 -92 262Z" fill="{top}"/>')
    B(f'<path d="M{-hip+4} 752 Q0 800 {hip-4} 752 L{hip+2} 816 Q0 862 {-hip-2} 816Z" fill="{cloth2}"/>')
    if female:                                         # saree end over the shoulder
        B(f'<path d="M{sh-120} 262 L{sh-18} 288 L{-hip+60} 830 L{-hip-4} 760Z" fill="{cloth}"/>')
        B(f'<path d="M{sh-26} 282 L{sh-8} 300 L{-hip+76} 836 L{-hip+50} 826Z" fill="{cloth2}"/>')
    if shawl:
        B(f'<path d="M{-sh+30} 268 L{-sh+120} 250 L{waist+10} 740 L{waist-70} 800Z" fill="{shawl}"/>')
    # neck and ornaments
    neck = f'<path d="M-58 90 L58 90 L70 246 Q0 292 -70 246Z" fill="{skin}"/>'
    if garland:
        B(beads(130, 270, 420, 27, 21, garland))
    if jewels:
        B(beads(96, 262, 70, 13, 12, GOLD))
        B(beads(118, 268, 160, 17, 11, GOLD2 if not snake else "#8a3a1c"))
        for s in (-1, 1):
            B(f'<ellipse cx="{s*(sh+8)}" cy="440" rx="48" ry="15" fill="{GOLD}"/>')
    if snake:
        B('<path d="M-88 220 C-120 300 -40 332 20 318 C86 302 112 262 92 212 C94 150 134 122 164 132" stroke="#3f8f76" stroke-width="32" fill="none" stroke-linecap="round"/>')
        B('<ellipse cx="172" cy="140" rx="30" ry="21" fill="#48a084"/>')
    # arms
    w = 62 if female else 82
    left = {"bless": ((-sh+20, 350), (-sh-110, 640), (-sh-66, 470)), "namaste": ((-sh+20, 350), (-sh-110, 680), (-30, 540)), "veena": ((-sh+20, 350), (-sh-120, 600), (-sh+40, 726))}.get(pose, ((-sh+20, 350), (-sh-60, 600), (-sh-22, 830)))
    right = ((sh-20, 350), (sh+110, 680), (30, 540)) if pose == "namaste" else ((sh-20, 350), (sh+130, 600), (sh-20, 500)) if pose == "veena" else ((sh-20, 350), (sh+100, 700), (sh-60, 620)) if holds else ((sh-20, 350), (sh+60, 600), (sh+22, 830))
    if pose == "veena":
        B(veena())
    B(limb(left, w, skin))
    B(limb(right, w, skin))
    if pose == "namaste":
        B(f'<path d="M-50 600 C-54 500 -26 400 0 372 C26 400 54 500 50 600 Q0 636 -50 600Z" fill="{skin}"/>')
        B('<path d="M0 380 L0 606" stroke="#3a1a10" stroke-width="4" opacity=".55"/>')
    elif pose == "veena":                              # one hand on the strings, one on the frets
        for hx, hy, a in ((-sh+58, 716, -20), (sh-34, 486, 24)):
            f = "".join(f'<rect x="{-34+i*18}" y="-70" width="17" height="66" rx="8" fill="{skin}"/>' for i in range(4))
            B(f'<g transform="translate({hx} {hy}) rotate({a})">{f}<path d="M-40 -18 Q-44 40 0 46 Q44 40 40 -18 Q0 -34 -40 -18Z" fill="{skin}"/></g>')
    else:
        B(hand_up(-sh-60, 380, skin, 1) if pose == "bless" else f'<path d="M{-sh-58} 830 Q{-sh-64} 920 {-sh-22} 936 Q{-sh+22} 920 {-sh+16} 830Z" fill="{skin}"/>')
        if holds == "ladle":                           # a golden ladle over a bowl of rice: she who feeds the world
            B(f'<path d="M{sh-250} 640 Q{sh-150} 660 {sh-50} 640 Q{sh-60} 760 {sh-150} 766 Q{sh-240} 760 {sh-250} 640Z" fill="{GOLD}"/>')
            B("<g>" + "".join(f'<circle cx="{sh-150+dx}" cy="{632+dy}" r="24" fill="#fff6e4"/>' for dx, dy in ((-66, 4), (-34, -14), (0, -22), (34, -14), (66, 4), (-16, -40), (18, -40))) + "</g>")
            B(f'<path d="M{sh-46} 640 L{sh+96} 350" stroke="{GOLD}" stroke-width="17" stroke-linecap="round"/><ellipse cx="{sh+106}" cy="328" rx="42" ry="28" fill="{GOLD}"/>')
        elif holds == "trident":
            x = sh + 70
            B(f'<rect x="{x-10}" y="-190" width="20" height="1680" rx="9" fill="{GOLD}"/>')
            B(f'<path d="M{x} -400 C{x+26} -340 {x+22} -266 {x+14} -200 L{x-14} -200 C{x-22} -266 {x-26} -340 {x} -400Z M{x-94} -350 C{x-104} -246 {x-54} -206 {x} -206 C{x+54} -206 {x+104} -246 {x+94} -350 C{x+122} -280 {x+116} -162 {x} -162 C{x-116} -162 {x-122} -280 {x-94} -350Z" fill="{GOLD}"/>')
        elif holds == "staff":
            B(f'<rect x="{sh+20}" y="120" width="26" height="1380" rx="12" fill="#8a5a30"/>')
        elif holds == "bowl":
            B(f'<path d="M{sh-180} 600 Q{sh-90} 624 {sh} 600 Q{sh-8} 706 {sh-90} 712 Q{sh-172} 706 {sh-180} 600Z" fill="#b06a38"/>')
        elif holds == "mallet":
            B(f'<path d="M{sh-70} 660 L{sh-44} 660 L{sh-36} 380 L{sh-78} 380Z" fill="#8a5a30"/><path d="M{sh-140} 300 L{sh+26} 300 L{sh+26} 400 L{sh-140} 400Z" fill="#a8764a"/>')
        elif holds == "sword":
            x = sh - 30
            B(f'<path d="M{x-24} 560 L{x+24} 560 L{x+20} -20 L{x} -90 L{x-20} -20Z" fill="#b8c4cc"/><path d="M{x-3} 550 L{x+3} 550 L{x+2} -60 L{x-2} -60Z" fill="#6a7a86"/><path d="M{x-84} 556 L{x+84} 556 L{x+84} 584 L{x-84} 584Z" fill="{GOLD2}"/><rect x="{x-16}" y="580" width="32" height="130" rx="12" fill="#5a2a18"/>')
        elif holds == "spear":
            x = sh + 33
            B(f'<rect x="{x-11}" y="-150" width="22" height="1640" rx="9" fill="#7a5030"/><path d="M{x} -310 L{x+40} -190 L{x} -140 L{x-40} -190Z" fill="#b8c4cc"/>')
        elif holds == "waterpot":
            c = sh - 66
            B(f'<path d="M{c-84} 740 C{c-100} 660 {c-50} 640 {c-34} 620 L{c+34} 620 C{c+50} 640 {c+100} 660 {c+84} 740 Q{c} 800 {c-84} 740Z" fill="{GOLD}"/><path d="M{c-88} 690 Q{c-140} 660 {c-140} 610 L{c-118} 606 Q{c-110} 650 {c-70} 664Z" fill="{GOLD}"/><path d="M{c-46} 604 L{c+46} 604 L{c+40} 628 L{c-40} 628Z" fill="{GOLD2}"/><path d="M{c-40} 610 Q{c} 500 {c+40} 610" stroke="{GOLD2}" stroke-width="14" fill="none"/>')
        elif holds == "lotus":
            c = sh - 66
            B("<g>" + "".join(f'<path d="M{c} 600 Q{c+a-26} 540 {c+a*1.5:.0f} {486+abs(a)*.5:.0f} Q{c+a+26} 540 {c} 600Z" fill="#f08ab0"/>' for a in (-60, -30, 0, 30, 60)) + "</g>")
        if holds:
            hx, hy = (sh+70, 640) if holds == "trident" else (sh+33, 640) if holds in ("staff", "spear") else (sh-30, 650) if holds == "sword" else (sh-66, 540) if holds == "waterpot" else (sh-56, 640)
            B(f'<path d="M{hx-44} {hy-40} Q{hx} {hy-62} {hx+44} {hy-40} L{hx+42} {hy+36} Q{hx} {hy+58} {hx-42} {hy+36}Z" fill="{skin}"/>')
    # the head goes on last but the neck sits under the ornaments
    o.append(neck)
    o.append(f'<g transform="translate(0 {230*(1-k):.0f}) scale({k})">' + "".join(body) + "</g>" if child else "".join(body))
    for s in (-1, 1):
        o.append(f'<ellipse cx="{s*112}" cy="-2" rx="20" ry="38" fill="{skin}"/>')
        if jewels:
            o.append(f'<circle cx="{s*116}" cy="52" r="16" fill="{GOLD}"/>')
    j, chin = (48, 150) if female or child else (60, 156)
    o.append(f'<path d="M-110 -60 C-116 -152 -70 -198 0 -198 C70 -198 116 -152 110 -60 L103 34 C98 78 {j} {chin} 0 {chin} C{-j} {chin} -98 78 -103 34Z" fill="{skin}"/>')
    if beard:
        long = 330 if beard != "#2a1a16" else 176
        o.append(f'<path d="M-104 26 C-104 110 -70 {long-40} 0 {long} C70 {long-40} 104 110 104 26 C88 66 58 72 44 74 Q0 56 -44 74 C-58 72 -88 66 -104 26Z" fill="{beard}"/>')
    n = 13 if female else 15
    o.append(f'<path d="M{-n} -34 L{n} -34 L{n+5} 26 Q{n+20} 44 {n+8} 54 Q0 66 {-n-8} 54 Q{-n-20} 44 {-n-5} 26Z" fill="{skin}"/>')
    face = [f'<path d="M-18 53 Q-11 46 -5 55 M18 53 Q11 46 5 55" stroke="#2a100a" stroke-width="4" fill="none" stroke-linecap="round"/>']
    bw = 9 if female else 14
    brow = beard if beard and beard != "#2a1a16" else "#1a1012"
    face.append(f'<path d="M-92 -58 Q-58 {-84-bw/2:.0f} -20 -64 L-20 {-64+bw} Q-58 {-84+bw:.0f} -92 -58Z M92 -58 Q58 {-84-bw/2:.0f} 20 -64 L20 {-64+bw} Q58 {-84+bw:.0f} 92 -58Z" fill="{brow}"/>')
    if mark == "shiva":
        face += [f'<path d="M-62 {y} Q0 {y-11} 62 {y} L60 {y+10} Q0 {y} -60 {y+10}Z" fill="#efe9dc"/>' for y in (-128, -109, -90)]
        face.append('<path d="M0 -140 Q20 -106 0 -74 Q-20 -106 0 -140Z" fill="#c8371e"/>' if snake else '<circle cx="0" cy="-100" r="12" fill="#c8371e"/>')
    elif mark == "vishnu":
        face.append('<path d="M-26 -150 L-14 -84 Q0 -66 14 -84 L26 -150 L12 -150 L6 -94 L-6 -94 L-12 -150Z" fill="#f4ecd8"/><rect x="-4" y="-150" width="8" height="58" rx="4" fill="#c8371e"/>')
    elif mark == "bindi":
        face.append(f'<circle cx="0" cy="-84" r="{11 if female else 9}" fill="#c8281e"/>')
    o.append('<g id="face-raw" opacity="1">' + "".join(face) + "</g>")
    o.append(eyes(iris, lid, female))
    if not (beard and beard != "#2a1a16"):
        o.append(mouth(lip))
    else:
        o.append(mouth(lip, 96, 30))
    # hair in front
    part = "Q0 -196 -60 -140 C-100 -118 -112 -80 -118 -24Z" if female else "C36 -152 -30 -154 -66 -134 C-100 -112 -112 -78 -118 -24Z"
    o.append(f'<path d="M-118 -24 C-132 -150 -86 -226 0 -226 C86 -226 132 -150 118 -24 C112 -80 100 -118 60 -140 {part}" fill="{hair}"/>')
    if crown:
        o.append(f'<path d="M-112 -160 Q0 -214 112 -160 L104 -236 L74 -270 L54 -232 L30 -320 L0 -386 L-30 -320 L-54 -232 L-74 -270 L-104 -236Z" fill="{GOLD}"/>')
        o.append(f'<path d="M-114 -156 Q0 -210 114 -156 L112 -184 Q0 -238 -112 -184Z" fill="{GOLD2}"/>')
        o.append('<circle cx="0" cy="-262" r="19" fill="#c8281e"/><circle cx="-58" cy="-196" r="11" fill="#2f8f6a"/><circle cx="58" cy="-196" r="11" fill="#2f8f6a"/>')
    if moon:
        o.append('<path d="M54 -286 A56 56 0 1 0 138 -350 A45 45 0 1 1 54 -286Z" fill="#fff2cf"/>')
    if female and not crown:
        o.append("<g>" + "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="#fff4e0"/>' for x, y in ((116, -128), (134, -100), (140, -68), (138, -36))) + "</g>")
    top_y = -430 if crown or bun or holds == "trident" else -250
    wide = 560
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-wide} {top_y} {2*wide} {1530-top_y}" width="{2*wide}" height="{1530-top_y}">\n'
            f"  <!-- {note} Drawn with respect. -->\n  " + "\n  ".join(o) + "\n</svg>\n")


BLUE = dict(skin="#7f9bd0", lid="#3e5590", lip="#5a5f9e")
CAST = {
    # name: (height as a fraction of the frame, figure options)
    "c-shiva": (.89, dict(note="Lord Shiva: matted hair, crescent moon, third eye, snake, trident, one hand blessing.", **BLUE, hair="#342a3a", cloth="#cf7a2c", cloth2="#8a4a1c", bun=True, mark="shiva", pose="bless", holds="trident", snake=True, moon=True)),
    "c-parvati": (.86, dict(note="Goddess Parvati: red and gold saree, crown, one hand blessing, a lotus in the other.", skin="#c98a5c", lid="#8a5030", lip="#a83a34", female=True, cloth="#b8202e", cloth2=GOLD, top="#1f7a56", crown=True, pose="bless", holds="lotus")),
    "c-annapurna": (.84, dict(note="Goddess Annapurna, who feeds the world: a bowl of rice and a golden ladle.", skin="#cc8e5e", lid="#8a5030", lip="#a83a34", female=True, cloth="#c8571e", cloth2=GOLD, top="#8a1e30", crown=True, garland="#f0a030", pose="bless", holds="ladle")),
    "c-vishnu": (.88, dict(note="Lord Vishnu: blue skin, yellow silk, tall crown, garland of flowers.", **BLUE, cloth="#e0a82e", cloth2="#b8202e", crown=True, mark="vishnu", garland="#f4ecd8", pose="bless", holds="lotus")),
    "c-king": (.88, dict(note="A king: gold crown, silk and jewels.", cloth="#8a2440", cloth2=GOLD, top="#5a1e50", crown=True, beard="#2a1a16", shawl=GOLD2)),
    "c-queen": (.82, dict(note="A queen: silk saree and a gold crown.", female=True, skin="#b8744a", cloth="#2a6a78", cloth2=GOLD, top="#8a2440", crown=True, pose="namaste")),
    "c-priest": (.84, dict(note="A temple priest: white dhoti, shawl, three lines of ash.", cloth="#e6dcc8", cloth2="#c8862e", bun=True, mark="shiva", beard="#2a1a16", shawl="#e6dcc8", jewels=False, pose="namaste")),
    "c-sage": (.86, dict(note="An old sage: white beard, ochre robes, a staff.", skin="#b07a50", hair="#d8d0c4", cloth="#c8702a", cloth2="#8a4a1c", shawl="#c8702a", bun=True, mark="shiva", beard="#e4dccf", jewels=False, holds="staff")),
    "c-carpenter": (.80, dict(note="The old carpenter of Puri (Vishwakarma in disguise): white beard, plain cotton, a wooden mallet.", skin="#a56c44", hair="#e2dacd", cloth="#d8c8a8", cloth2="#8a6a42", shawl="#b89a6a", beard="#ece5d8", jewels=False, mark="none", holds="mallet")),
    "c-man": (.84, dict(note="A villager: plain cotton dhoti and shawl.", cloth="#cdbb98", cloth2="#7a5a34", shawl="#8a5a3a", beard="#2a1a16", jewels=False, mark="none")),
    "c-woman": (.79, dict(note="A village woman: cotton saree, flowers in her hair.", female=True, cloth="#c89a34", cloth2="#1f6a4c", top="#1f6a4c", pose="namaste", jewels=False)),
    "c-boy": (.62, dict(note="A boy: simple dhoti and a bright waistband.", child=True, cloth="#d8a23a", cloth2="#b8302a", jewels=False, pose="namaste", mark="none")),
    "c-girl": (.60, dict(note="A girl: bright skirt and blouse, flowers in her hair.", child=True, female=True, cloth="#b8406a", cloth2=GOLD, top="#e0a030", jewels=False)),
    "c-saraswati": (.85, dict(note="Goddess Saraswati: white saree, crown, veena, the book and the prayer beads.", skin="#dcae86", lid="#9a6a48", lip="#b04a44", female=True, cloth="#f0e8da", cloth2=GOLD, top="#e8dcc8", crown=True, garland="#fff8e8", pose="veena", arms4=True)),
    "c-brahma": (.87, dict(note="Lord Brahma: four faces (three seen), white beard, red robe, book, beads and water pot.", skin="#c98a5c", lid="#8a5030", hair="#cfc6ba", cloth="#b8302a", cloth2=GOLD, shawl="#d8702a", beard="#ece5d8", crown=True, mark="vishnu", holds="waterpot", faces=True, arms4=True)),
    "c-vasishtha": (.85, dict(note="Sage Vasishtha: white hair and beard, pale ochre robes, one hand blessing.", skin="#b07a50", hair="#d8d0c4", cloth="#d8a860", cloth2="#a8702c", shawl="#e6d0a0", bun=True, mark="shiva", beard="#ece5d8", jewels=False, pose="bless")),
    "c-arundhati": (.79, dict(note="Arundhati, Sage Vasishtha's wife: a plain cream saree, flowers in her hair.", female=True, skin="#b8784e", hair="#4a3c38", cloth="#e2cfa6", cloth2="#a8402c", top="#a8402c", jewels=False)),
    "c-vishwamitra": (.88, dict(note="King Kaushika after he left his crown and became the sage Vishwamitra: same face, matted hair, dark ochre.", cloth="#a8481e", cloth2="#6a2a14", shawl="#a8481e", bun=True, mark="shiva", beard="#2a1a16", jewels=False)),
    "c-vishwamitra-sword": (.88, dict(note="Vishwamitra, angry, with a sword.", cloth="#a8481e", cloth2="#6a2a14", shawl="#a8481e", bun=True, mark="shiva", beard="#2a1a16", jewels=False, holds="sword")),
    "c-soldier": (.84, dict(note="One of the king's soldiers: red tunic, spear.", skin="#9a5a36", cloth="#5a4a3a", cloth2="#8a2440", top="#8a2440", beard="#2a1a16", jewels=False, mark="none", holds="spear")),
    "c-beggar": (.84, dict(note="A wandering ascetic holding out his bowl (Shiva comes to Annapurna like this).", **BLUE, hair="#342a3a", cloth="#a8632e", cloth2="#6a3a1c", bun=True, mark="shiva", jewels=False, holds="bowl")),
}


def main():
    mpath = ROOT / "manifest.json"
    man = json.loads(mpath.read_text())
    for name, (h, opts) in CAST.items():
        (ROOT / "characters" / f"{name}.svg").write_text(figure(**opts))
        man["characters"][name] = {"svg": f"characters/{name}.svg", "height": h, "kind": "standing", "aim": .17 if h > .7 else .22}
    mpath.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(CAST)} figures written")


if __name__ == "__main__":
    main()
