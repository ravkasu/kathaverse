"""Art for Episodes 35-36 in the cinematic look. Run from channels/kathaverse.
Ep 35 Saraswati and the first sound (Gnana Saraswati temple, Basar, Telangana)
Ep 36 Vishwamitra and Nandini, the wishing cow (Vashishta Gufa, near Rishikesh, Uttarakhand)
The people come from cinematic_cast.py; here are the cow, the props and the backgrounds."""
import math
import random
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")
GOLD = "#e2a63c"


def svg(folder, name, w, h, note, body):
    (folder / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n  <!-- {note} -->\n{body}\n</svg>\n')


def bg(name, note, body):
    svg(B, name, 1920, 1080, note, body)


def sky(i, a, b, c=None):
    mid = f'<stop offset="55%" stop-color="{c}"/>' if c else ""
    return f'<defs><linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{a}"/>{mid}<stop offset="100%" stop-color="{b}"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#{i})"/>'


# ---------------------------------------------------------------- Nandini and her calf, side on, the face turned to us
def leg(x, w, h, col, hoof="#4a3428"):
    return (f'<path d="M{x-w} {-h} C{x-w*.9:.0f} {-h*.55:.0f} {x-w*.55:.0f} {-h*.5:.0f} {x-w*.5:.0f} -30 L{x+w*.5:.0f} -30 C{x+w*.55:.0f} {-h*.5:.0f} {x+w*.9:.0f} {-h*.55:.0f} {x+w} {-h} C{x+w} {-h-90} {x-w} {-h-90} {x-w} {-h}Z" fill="{col}"/>'
            f'<path d="M{x-w*.56:.0f} -36 L{x+w*.56:.0f} -36 L{x+w*.7:.0f} 0 L{x-w*.7:.0f} 0Z" fill="{hoof}"/>')


def cow_face(coat, calf=False):
    ear = "".join(f'<path d="M{s*92} -86 C{s*150} -130 {s*220} -110 {s*236} -60 C{s*200} -30 {s*130} -34 {s*92} -52Z" fill="{coat}"/><path d="M{s*118} -82 C{s*156} -106 {s*196} -92 {s*210} -64 C{s*180} -48 {s*142} -50 {s*118} -62Z" fill="#d8a08a"/>' for s in (-1, 1))
    horn = "" if calf else "".join(f'<path d="M{s*48} -150 C{s*70} -230 {s*130} -250 {s*112} -330 C{s*170} -270 {s*160} -180 {s*92} -132Z" fill="#c8a878"/><circle cx="{s*112}" cy="-326" r="15" fill="{GOLD}"/>' for s in (-1, 1))
    head = (f'<path d="M-104 -90 C-100 -160 -50 -178 0 -178 C50 -178 100 -160 104 -90 C106 -20 80 40 74 100 C70 150 40 172 0 172 C-40 172 -70 150 -74 100 C-80 40 -106 -20 -104 -90Z" fill="{coat}"/>'
            '<path d="M-70 92 C-76 60 -40 50 0 50 C40 50 76 60 70 92 C80 150 44 174 0 174 C-44 174 -80 150 -70 92Z" fill="#c88a78"/>')
    raw = '<g id="face-raw" opacity="1"><ellipse cx="-32" cy="92" rx="11" ry="15" fill="#4a2018"/><ellipse cx="32" cy="92" rx="11" ry="15" fill="#4a2018"/><path d="M0 -146 Q18 -118 0 -92 Q-18 -118 0 -146Z" fill="#c8281e"/><circle cx="0" cy="-78" r="8" fill="#f0b83a"/></g>'
    op = "".join(f'<ellipse cx="{x}" cy="-44" rx="30" ry="27" fill="#140a08"/><ellipse cx="{x}" cy="-40" rx="24" ry="19" fill="#4a2414"/><circle cx="{x}" cy="-44" r="15" fill="#080404"/><circle cx="{x-9}" cy="-54" r="7.5" fill="#fff"/><circle cx="{x+8}" cy="-34" r="3.5" fill="#fff" opacity=".7"/>'
                 f'<path d="M{x-36} -52 Q{x} -86 {x+36} -52" stroke="#140a08" stroke-width="8" fill="none" stroke-linecap="round"/>' for x in (-60, 60))
    cl = "".join(f'<path d="M{x-34} -44 Q{x} -14 {x+34} -44" stroke="#140a08" stroke-width="9" fill="none" stroke-linecap="round"/>' for x in (-60, 60))
    mouth = ('<g id="mouth-open"><path d="M-36 128 Q0 118 36 128 Q28 164 0 166 Q-28 164 -36 128Z" fill="#3a120e"/><path d="M-22 150 Q0 138 22 150 Q14 163 0 164 Q-14 163 -22 150Z" fill="#c86a62"/></g>'
             '<g id="mouth-closed"><path d="M-38 130 Q-18 146 0 134 Q18 146 38 130" stroke="#4a2018" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
    return ear + horn + head + raw + f'<g id="eyes-open">{op}</g><g id="eyes-closed">{cl}</g>' + mouth


def cow(calf=False, rope=False):
    coat, shadow = ("#f2eadc", "#d8cbb6") if not calf else ("#e8d2b0", "#ccb08a")
    o = [f'<path d="M-452 -560 C-520 -480 -500 -330 -486 -250" stroke="{coat}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-508 -268 C-520 -200 -500 -150 -480 -130 C-460 -160 -452 -220 -466 -268Z" fill="#8a6a50"/>',
         leg(-300, 56, 330, shadow), leg(190, 52, 330, shadow),
         f'<path d="M-450 -520 C-440 -640 -300 -630 -180 -612 C-60 -596 30 -606 90 -660 C150 -716 240 -700 280 -610 C318 -500 300 -360 236 -300 C120 -240 -40 -226 -200 -240 C-350 -250 -462 -330 -450 -520Z" fill="{coat}"/>',
         leg(-392, 66, 350, coat), leg(120, 60, 340, coat),
         f'<path d="M90 -652 C170 -700 210 -850 330 -850 L430 -690 C424 -560 400 -440 310 -340 C250 -290 180 -330 150 -420 C130 -500 110 -590 90 -652Z" fill="{coat}"/>']
    if not calf:
        o.append('<ellipse cx="-250" cy="-236" rx="86" ry="40" fill="#e0b0a0"/>')
        o.append(f'<path d="M-330 -628 C-200 -606 -120 -600 -40 -604 C-30 -500 -40 -420 -60 -360 C-150 -340 -250 -350 -330 -372 C-350 -460 -350 -550 -330 -628Z" fill="#a8242e"/><path d="M-334 -400 C-250 -372 -150 -366 -56 -386 L-62 -350 C-150 -330 -250 -338 -332 -364Z" fill="{GOLD}"/>'
                 + "<g>" + "".join(f'<circle cx="{-300 + i*46}" cy="{-486 + (i % 2)*26}" r="13" fill="{GOLD}"/>' for i in range(6)) + "</g>")
    else:
        o.append('<g opacity=".85">' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="26" ry="18" fill="#f6ead2"/>' for x, y in ((-330, -520), (-230, -470), (-130, -530), (-20, -470), (-280, -400))) + "</g>")
    beads = "<g>" + "".join(f'<circle cx="{158 + i*23.5:.0f}" cy="{-600 + 150*4*(i/11)*(1-i/11) + i*3:.0f}" r="21" fill="{("#f0902a", "#ffd060", "#fff4e0")[i % 3]}"/>' for i in range(12)) + "</g>"
    if not rope and not calf:
        o.append(beads)
    if rope:
        o.append('<path d="M150 -610 C190 -450 340 -440 420 -600" stroke="#a87a44" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M356 -500 C500 -440 700 -560 980 -470" stroke="#a87a44" stroke-width="22" fill="none" stroke-linecap="round"/>')
    if not rope:
        o.append(f'<path d="M270 -400 C266 -442 314 -442 310 -400 L324 -366 L256 -366Z" fill="{GOLD}"/><circle cx="290" cy="-358" r="11" fill="#8a5a1c"/>')
    k = 1.12 if calf else 1.0
    o.append(f'<g transform="translate(350 -800) scale({k}) rotate(4)">{cow_face(coat, calf)}</g>')
    return "".join(o)


for name, kw, note in (("c-nandini", {}, "Nandini, the wish-giving cow of Sage Vasishtha: white, gentle, with a garland and a red cloth."),
                       ("c-nandini-tied", {"rope": True}, "Nandini with the king's rope around her neck, held from the right.")):
    w = 1520 if kw else 1160
    svg(C, name, w, 1190, note, f'<g transform="translate(540 1180)">{cow(**kw)}</g>')
svg(C, "c-calf", 1160, 1120, "Nandini's little calf.", f'<g transform="translate(540 1110)">{cow(calf=True)}</g>')

# ---------------------------------------------------------------- props
rng = random.Random(8)


def ghost(x, y, k):
    """One soldier of light: a plain bright shape with a spear, no face."""
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({k:.2f})"><circle cy="-330" r="40" fill="#fff6d0"/><path d="M-46 -350 Q0 -420 46 -350 L52 -334 L-52 -334Z" fill="#ffd870"/>'
            '<path d="M-84 -190 C-84 -270 -40 -286 0 -286 C40 -286 84 -270 84 -190 L62 0 L-62 0Z" fill="#ffeeb0"/><path d="M104 0 L104 -420" stroke="#fff2c0" stroke-width="11"/><path d="M104 -480 L124 -420 L84 -420Z" fill="#fffbe8"/>'
            '<ellipse cx="-50" cy="-150" rx="48" ry="62" fill="#ffd870"/></g>')


rows = "".join(ghost(110 + i * 180 + (90 if r % 2 else 0), 330 + r * 130, .62 + r * .16) for r in range(3) for i in range(10 - r % 2))
svg(C, "light-army", 1920, 620, "An army of light: rows of bright, faceless soldiers.", f"<g>{rows}</g>")
svg(C, "crown-ground", 580, 390, "The king's crown, left on the ground.",
    f'<g transform="translate(30 24) rotate(-9 260 200)"><path d="M60 250 Q260 330 460 250 L486 90 L384 160 L330 40 L260 130 L190 40 L136 160 L34 90Z" fill="{GOLD}"/><path d="M58 236 Q260 316 462 236 L456 284 Q260 356 64 284Z" fill="#b87a1e"/>'
    '<circle cx="260" cy="226" r="26" fill="#c8281e"/><circle cx="150" cy="216" r="15" fill="#2f8f6a"/><circle cx="370" cy="216" r="15" fill="#2f8f6a"/></g>')
svg(C, "sword-ground", 900, 170, "The sword, fallen on the ground.",
    f'<g transform="rotate(5 450 85)"><path d="M250 66 L820 74 L880 88 L820 102 L250 110Z" fill="#b8c4cc"/><path d="M256 84 L850 87 L256 92Z" fill="#6a7a86"/><path d="M222 20 L250 20 L250 156 L222 156Z" fill="{GOLD}"/><rect x="60" y="70" width="166" height="36" rx="14" fill="#5a2a18"/><circle cx="56" cy="88" r="24" fill="{GOLD}"/></g>')
svg(C, "water-drop", 200, 280, "One drop of water.", '<path d="M100 14 C140 110 184 150 184 196 A84 80 0 0 1 16 196 C16 150 60 110 100 14Z" fill="#8ad4f0"/><g id="face-raw" opacity="1"><path d="M58 190 Q56 150 82 122" stroke="#fff" stroke-width="13" fill="none" stroke-linecap="round"/></g>')

svg(C, "full-moon", 400, 400, "The full moon.", '<circle cx="200" cy="200" r="190" fill="#f6f2e2"/><g id="face-raw" opacity=".5"><circle cx="140" cy="150" r="40" fill="#d8d4c4"/><circle cx="260" cy="230" r="54" fill="#d8d4c4"/><circle cx="170" cy="290" r="26" fill="#d8d4c4"/><circle cx="270" cy="110" r="22" fill="#d8d4c4"/></g>')


def mari(x, y, r, n=11):
    c = ("#f0902a", "#ffc23a", "#e87a1c")
    return f'<g><circle cx="{x}" cy="{y}" r="{r}" fill="#d86a14"/>' + "".join(f'<circle cx="{x + r*.72*math.cos(i/n*6.283):.1f}" cy="{y + r*.72*math.sin(i/n*6.283):.1f}" r="{r*.34:.1f}" fill="{c[i % 3]}"/>' for i in range(n)) + f'<circle cx="{x}" cy="{y}" r="{r*.42:.0f}" fill="#ffd060"/></g>'


book = lambda x, y, w, h, col, tilt=0: (f'<g transform="translate({x} {y}) rotate({tilt})"><path d="M{-w/2} {-h} L{w/2} {-h} L{w/2} 0 L{-w/2} 0Z" fill="{col}"/><path d="M{-w/2+16} {-h+9} L{w/2+5} {-h+9} L{w/2+5} -9 L{-w/2+16} -9Z" fill="#f4e8cc"/>'
                                        f'<path d="M{-w/2} {-h} L{-w/2+30} {-h} L{-w/2+30} 0 L{-w/2} 0Z" fill="{col}"/></g>')
svg(C, "books-flowers", 1200, 420, "Books, a slate, a pen and marigolds laid at the goddess's feet.",
    '<path d="M20 360 L1180 360 L1200 414 L0 414Z" fill="#b8202e"/><path d="M10 392 L1190 392 L1200 416 L0 416Z" fill="#e2a63c"/>'
    + book(330, 362, 420, 66, "#2a6a78") + book(340, 296, 380, 58, "#a8402c") + book(322, 238, 340, 52, "#c8902c", -2)
    + book(860, 362, 400, 62, "#6a3a78") + '<g transform="translate(860 302) rotate(-3)"><path d="M-160 -10 Q-80 -58 0 -16 Q80 -58 160 -10 L170 6 Q80 -34 0 6 Q-80 -34 -170 6Z" fill="#f8eed6"/><path d="M-172 4 Q-80 -34 0 8 Q80 -34 172 4 L172 16 Q80 -20 0 20 Q-80 -20 -172 16Z" fill="#8a5a30"/></g>'
    '<path d="M560 356 L640 150 L656 156 L588 362Z" fill="#e8dcc4"/><path d="M640 150 Q700 60 720 20 Q730 110 656 158Z" fill="#fff6e4"/>'
    + mari(120, 340, 44) + mari(592, 372, 34) + mari(1080, 334, 48) + mari(1010, 372, 32) + mari(330, 168, 32) + mari(196, 376, 30))

grain = "".join(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="9" ry="4.6" transform="rotate({rng.randint(0,170)} {x:.0f} {y:.0f})" fill="{rng.choice(("#fffaf0", "#e2d6bc", "#f4ead6"))}"/>'
                for x, y in ((rng.uniform(120, 1080), rng.uniform(110, 590)) for _ in range(420)))
svg(C, "rice-letter", 1200, 700, "A tray of rice seen from above, with Om drawn in it by a small finger.",
    '<rect x="10" y="10" width="1180" height="680" rx="70" fill="#b8762c"/><rect x="34" y="34" width="1132" height="632" rx="56" fill="#8a5418"/><rect x="70" y="66" width="1060" height="568" rx="40" fill="#efe4cc"/>'
    f'<g>{grain}</g><g id="face-raw" opacity="1" transform="translate(212 -30) scale(1.9)"><g stroke="#7a4a20" stroke-width="25" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M118 150 Q140 118 172 132 Q196 148 176 182 Q164 198 146 200 Q186 196 198 232 Q206 274 162 284 Q126 288 112 260"/><path d="M190 210 Q224 176 252 200 Q278 228 262 268 Q248 300 276 302 Q300 302 304 270"/><path d="M228 122 Q264 148 304 116"/></g><circle cx="268" cy="94" r="14" fill="#7a4a20"/></g>'
    + mari(96, 610, 46) + mari(1106, 92, 46) + mari(1050, 634, 34))


# ---------------------------------------------------------------- backgrounds
def tree(x, y, k, col="#4f7f42", dark="#3f6a36", trunk="#5a4028"):
    blob = ((0, -330, 150), (-120, -270, 110), (120, -260, 116), (-60, -400, 100), (70, -400, 104))
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-26 0 C-16 -100 -20 -180 -10 -260 L16 -260 C18 -180 18 -100 34 0Z" fill="{trunk}"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="{col if i % 2 else dark}"/>' for i, (a, b, r) in enumerate(blob)) + "</g>")


def peak(x, y, w, h, col, snow="#f4f6f8"):
    return (f'<path d="M{x-w} {y} L{x-w*.3:.0f} {y-h*.72:.0f} L{x} {y-h} L{x+w*.36:.0f} {y-h*.62:.0f} L{x+w} {y}Z" fill="{col}"/>'
            f'<path d="M{x-w*.3:.0f} {y-h*.72:.0f} L{x} {y-h} L{x+w*.36:.0f} {y-h*.62:.0f} L{x+w*.16:.0f} {y-h*.66:.0f} L{x+w*.04:.0f} {y-h*.54:.0f} L{x-w*.1:.0f} {y-h*.68:.0f}Z" fill="{snow}"/>')


bird = lambda x, y, k: f'<path d="M{x-40*k:.0f} {y-14*k:.0f} Q{x-18*k:.0f} {y-34*k:.0f} {x} {y} Q{x+18*k:.0f} {y-34*k:.0f} {x+40*k:.0f} {y-14*k:.0f}" stroke="#2a3038" stroke-width="{7*k:.0f}" fill="none" stroke-linecap="round"/>'
bg("first-valley", "The new world: snow peaks, a tall waterfall, a river, trees and birds.",
   sky("fv", "#6fb0dc", "#fbe6bc") + '<circle cx="380" cy="250" r="84" fill="#fff4cc"/>' + peak(420, 640, 460, 380, "#7a90a8") + peak(1560, 640, 520, 460, "#7288a0") + peak(960, 640, 420, 300, "#8aa0b4")
   + '<path d="M0 640 Q300 560 620 610 L760 420 Q960 350 1160 420 L1300 610 Q1620 560 1920 640 L1920 1080 L0 1080Z" fill="#6f9a5a"/>'
   '<path d="M800 430 Q960 380 1120 430 L1180 700 L740 700Z" fill="#6a6258"/><path d="M890 404 Q960 392 1030 404 L1052 720 L868 720Z" fill="#d8f0fa"/>'
   + "".join(f'<path d="M{x} 404 L{x + (x-960)*.24:.0f} 716" stroke="#fff" stroke-width="{w}"/>' for x, w in ((910, 8), (938, 12), (966, 7), (992, 13), (1014, 7)))
   + '<ellipse cx="960" cy="724" rx="190" ry="34" fill="#f2fbff"/><path d="M800 720 Q960 690 1120 720 C1160 800 1080 850 1240 930 L1420 1080 L560 1080 L700 930 C840 850 760 800 800 720Z" fill="#62b0d8"/>'
   '<g stroke="#c4e8f6" stroke-width="8" fill="none" stroke-linecap="round"><path d="M860 800 Q960 786 1050 802"/><path d="M800 880 Q960 860 1100 884"/><path d="M740 970 Q900 946 1040 974"/><path d="M1000 1030 Q1120 1010 1240 1034"/></g>'
   + tree(180, 800, 1.1) + tree(430, 760, .74) + tree(1500, 760, .8) + tree(1770, 810, 1.15) + bird(640, 250, 1.1) + bird(740, 190, .8) + bird(1220, 230, 1.0) + bird(1310, 300, .7)
   + '<path d="M0 860 Q300 800 600 900 Q660 990 560 1080 L0 1080Z" fill="#83b45c"/><path d="M1920 850 Q1560 800 1330 910 Q1300 1000 1420 1080 L1920 1080Z" fill="#83b45c"/>'
   + "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="{c}"/>' for x, y, c in ((120, 930, "#f8d850"), (240, 1000, "#f4f0e4"), (400, 940, "#f08ab0"), (1520, 950, "#f8d850"), (1660, 1010, "#f08ab0"), (1810, 940, "#f4f0e4"))))

trunks = "".join(f'<path d="M{x-w} 860 C{x-w*.6:.0f} 560 {x-w*.8:.0f} 260 {x-w*.5:.0f} 0 L{x+w*.5:.0f} 0 C{x+w*.8:.0f} 260 {x+w*.6:.0f} 560 {x+w} 860Z" fill="{c}"/>' for x, w, c in (
    (560, 34, "#6a7a5a"), (800, 30, "#74845e"), (1120, 32, "#6a7a5a"), (1380, 36, "#74845e"), (150, 90, "#4a3a28"), (380, 58, "#5a4632"), (1580, 62, "#5a4632"), (1800, 96, "#4a3a28")))
bg("deep-forest", "Deep in the first forest: tall trunks, ferns, soft light far away between the trees.",
   sky("df", "#4a7a52", "#d8e4a8", "#a8cc88") + '<ellipse cx="960" cy="560" rx="420" ry="380" fill="#f4f4c8" opacity=".55"/>' + trunks
   + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in ((60, 60, 190, "#33583a"), (340, 20, 170, "#3f6a42"), (660, -30, 150, "#4a7a4a"), (1000, -60, 160, "#44724a"), (1320, -20, 160, "#4a7a4a"), (1620, 30, 180, "#3f6a42"), (1880, 70, 190, "#33583a")))
   + '<path d="M0 850 Q960 800 1920 850 L1920 1080 L0 1080Z" fill="#5f8248"/><path d="M820 830 Q960 818 1100 830 L1300 1080 L620 1080Z" fill="#a89a68"/>'
   + "".join(f'<g transform="translate({x} {y})">' + "".join(f'<path d="M0 0 Q{a*.5:.0f} {-b} {a} {-b*.62:.0f}" stroke="#3f6a36" stroke-width="13" fill="none" stroke-linecap="round"/>' for a, b in ((-110, 90), (-60, 130), (0, 150), (60, 130), (110, 90))) + "</g>"
             for x, y in ((110, 960), (420, 910), (1480, 910), (1790, 960), (300, 1050), (1640, 1050))))

garland = lambda y, sag, n, r: "".join(f'<circle cx="{1920*i/n:.0f}" cy="{y + sag*4*((i*4/n) % 1)*(1-(i*4/n) % 1):.0f}" r="{r}" fill="{("#f0902a", "#ffc23a")[i % 2]}"/>' for i in range(n + 1))
lamp = lambda x, y, k=1: f'<g transform="translate({x} {y}) scale({k})"><path d="M-10 0 L10 0 L16 230 L-16 230Z" fill="#c88a34"/><path d="M-60 230 L60 230 L76 256 L-76 256Z" fill="#a87024"/><path d="M-62 -26 L62 -26 L36 14 L-36 14Z" fill="#e2a63c"/><path d="M0 -118 Q32 -62 0 -26 Q-32 -62 0 -118Z" fill="#ffc24a"/><path d="M0 -84 Q14 -56 0 -34 Q-14 -56 0 -84Z" fill="#fff2b8"/></g>'
bg("puja-room", "A home on Vasant Panchami: yellow walls, marigold garlands, tall lamps, a low altar.",
   '<rect width="1920" height="1080" fill="#d8a84a"/>' + "".join(f'<path d="M{x} 0 L{x} 800" stroke="#c8963a" stroke-width="7"/>' for x in range(120, 1920, 240))
   + '<path d="M600 800 L600 330 Q960 40 1320 330 L1320 800Z" fill="#f0cc78"/><path d="M660 800 L660 356 Q960 118 1260 356 L1260 800Z" fill="#8a3a28"/><path d="M600 800 L600 330 Q960 40 1320 330 L1320 800" fill="none" stroke="#a8641e" stroke-width="16"/>'
   + garland(40, 130, 96, 17) + lamp(470, 560) + lamp(1450, 560) + '<rect y="800" width="1920" height="280" fill="#a8603a"/>' + "".join(f'<path d="M{960 + (x-960)*.6:.0f} 800 L{x} 1080" stroke="#8a4a2a" stroke-width="5"/>' for x in range(-600, 2600, 320))
   + "".join(f'<circle cx="{x + a*math.cos(t*.785):.0f}" cy="{980 + a*.4*math.sin(t*.785):.0f}" r="8" fill="#f8ecd0"/>' for x in (250, 1670) for a in (34, 74) for t in range(8)))


def gopuram(x, y, k, col="#ecdcc0", trim="#d8a860"):
    o = []
    for i in range(5):
        w, yy = 380 - i * 54, -250 - i * 92
        o.append(f'<path d="M{-w/2} {yy} L{w/2} {yy} L{w/2-16} {yy-78} L{-w/2+16} {yy-78}Z" fill="{col}"/><rect x="{-w/2-10}" y="{yy-92}" width="{w+4}" height="18" fill="{trim}"/>')
        n = 5 - i // 2
        o += [f'<path d="M{a-13} {yy-8} L{a-13} {yy-44} Q{a} {yy-64} {a+13} {yy-44} L{a+13} {yy-8}Z" fill="#a87048"/>' for a in ((j - (n-1)/2) * (w-70)/n for j in range(n))]
    top = -250 - 5 * 92
    o.append(f'<path d="M-92 {top+4} Q-84 {top-70} 0 {top-78} Q84 {top-70} 92 {top+4}Z" fill="{trim}"/>' + "".join(f'<path d="M{a-10} {top-60} L{a} {top-118} L{a+10} {top-60}Z" fill="{GOLD}"/>' for a in (-52, -26, 0, 26, 52)))
    return f'<g transform="translate({x} {y}) scale({k})"><rect x="-200" y="-250" width="400" height="250" fill="{col}"/><rect x="-214" y="-262" width="428" height="24" fill="{trim}"/><path d="M-62 0 L-62 -150 Q0 -210 62 -150 L62 0Z" fill="#4a2618"/>{"".join(o)}</g>'


bg("basar-temple", "Gnana Saraswati temple, Basar, Telangana (illustrated): a pale entrance tower, long walls, the wide Godavari and its bathing steps.",
   sky("bt", "#7ab4dc", "#fde4b8") + '<circle cx="1500" cy="260" r="84" fill="#fff4cc"/><path d="M0 640 Q400 580 900 620 Q1400 580 1920 640 L1920 760 L0 760Z" fill="#7a9a68"/>'
   + tree(200, 740, .9) + tree(420, 740, .66) + tree(1500, 740, .8) + tree(1740, 740, .95) + '<rect x="420" y="590" width="1080" height="150" fill="#e4d0ac"/><rect x="404" y="572" width="1112" height="26" fill="#d8a860"/>'
   + "".join(f'<path d="M{x-24} 740 L{x-24} 650 Q{x} 622 {x+24} 650 L{x+24} 740Z" fill="#8a5a3a"/>' for x in (480, 580, 680, 1240, 1340, 1440)) + gopuram(960, 744, .78)
   + "".join(f'<rect x="0" y="{740+i*28}" width="1920" height="28" fill="{("#d0b088", "#b89468")[i % 2]}"/>' for i in range(4)) + '<rect y="852" width="1920" height="228" fill="#5aa4c8"/>'
   '<g stroke="#b8e0f0" stroke-width="8" fill="none" stroke-linecap="round"><path d="M100 900 Q260 886 420 902"/><path d="M620 950 Q800 934 980 952"/><path d="M1200 904 Q1380 888 1560 906"/><path d="M260 1020 Q460 1002 660 1022"/><path d="M1360 1010 Q1560 992 1760 1012"/></g>'
   '')

hut = lambda x, y, k: (f'<g transform="translate({x} {y}) scale({k})"><path d="M-230 0 L-230 -210 L230 -210 L230 0Z" fill="#c8a070"/><path d="M-310 -190 C-200 -260 -90 -400 0 -430 C90 -400 200 -260 310 -190 Q0 -150 -310 -190Z" fill="#8a6a3c"/>'
                       + "".join(f'<path d="M{a*.12:.0f} -420 Q{a*.6:.0f} -300 {a} -186" stroke="#a88450" stroke-width="9" fill="none"/>' for a in (-260, -170, -85, 0, 85, 170, 260))
                       + '<path d="M-56 0 L-56 -130 Q0 -176 56 -130 L56 0Z" fill="#3a2414"/><path d="M110 -70 L110 -140 L180 -140 L180 -70Z" fill="#f0b850"/><path d="M145 -140 L145 -70 M110 -105 L180 -105" stroke="#5a3a20" stroke-width="8"/></g>')
hearth = '<g transform="translate(960 856)"><path d="M-110 0 L-86 -40 L86 -40 L110 0Z" fill="#8a4a30"/><path d="M-50 -38 Q-66 -92 -22 -132 Q-16 -90 6 -160 Q62 -92 48 -38Z" fill="#ff8a2a"/><path d="M-24 -38 Q-30 -76 4 -106 Q32 -72 22 -38Z" fill="#ffe08a"/></g>'
bg("vasishtha-ashram", "Sage Vasishtha's hermitage: two thatched huts, a sacred fire, big trees, hills behind.",
   sky("va", "#82b8dc", "#fbe6c0") + peak(1500, 640, 420, 300, "#8098a8") + '<path d="M0 620 Q500 520 1000 600 Q1500 540 1920 620 L1920 800 L0 800Z" fill="#6f9660"/>' + tree(90, 800, 1.35) + tree(1840, 800, 1.35) + tree(760, 730, .62) + tree(1180, 730, .66)
   + hut(420, 800, .94) + hut(1480, 800, .94) + '<path d="M0 780 Q960 740 1920 780 L1920 1080 L0 1080Z" fill="#b8985e"/><path d="M0 780 Q300 760 620 772 Q400 830 0 840Z" fill="#7fa65a"/><path d="M1920 780 Q1620 760 1300 772 Q1520 830 1920 840Z" fill="#7fa65a"/>' + hearth
   + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.34:.0f}" fill="#a08048"/>' for x, y, r in ((240, 960, 60), (620, 1010, 80), (1320, 980, 70), (1700, 1030, 84))))

rock = "".join(f'<path d="M{x} {y} q{a} {b} {c} {d}" stroke="#6a5e50" stroke-width="9" fill="none" stroke-linecap="round"/>' for x, y, a, b, c, d in ((420, 330, 60, 60, 40, 150), (640, 220, 50, 40, 60, 110), (1270, 260, -40, 70, 10, 150), (1480, 380, -50, 60, -20, 150), (560, 560, 40, 30, 20, 100), (1390, 600, -30, 40, -10, 90)))
bg("vashishta-gufa", "Vashishta Gufa near Rishikesh (illustrated): the small mouth of a cave under a rock, fig trees, the Ganga beside it.",
   sky("vg", "#84b8d8", "#f6e8c8") + '<path d="M0 520 Q300 300 700 420 Q1100 260 1500 400 Q1750 320 1920 440 L1920 800 L0 800Z" fill="#6a8a62"/>'
   '<path d="M250 860 C250 560 340 260 620 190 C840 120 1100 110 1300 200 C1560 300 1640 600 1660 860Z" fill="#9a8a76"/>' + rock
   + '<path d="M700 860 C690 640 780 500 950 496 C1120 500 1210 640 1200 860Z" fill="#6e6050"/><path d="M750 860 C746 670 816 552 950 548 C1084 552 1154 670 1150 860Z" fill="#1a100a"/><path d="M930 800 Q956 742 950 706 Q990 748 974 800Z" fill="#ffb83a"/><path d="M910 800 L990 800 L976 822 L924 822Z" fill="#c88a34"/>'
   + tree(170, 850, 1.4) + tree(1760, 850, 1.5) + tree(420, 300, .5) + tree(1480, 330, .56) + '<path d="M0 850 Q960 820 1920 850 L1920 960 L0 960Z" fill="#c8b088"/>'
   + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.5:.0f}" fill="{c}"/>' for x, y, r, c in ((120, 950, 70, "#a89a88"), (300, 966, 44, "#8a7e6e"), (540, 958, 56, "#b0a290"), (1360, 960, 60, "#a89a88"), (1580, 956, 80, "#8a7e6e"), (1800, 964, 56, "#b0a290")))
   + '<rect y="966" width="1920" height="114" fill="#4f9cbc"/><g stroke="#c0e6f2" stroke-width="8" fill="none" stroke-linecap="round"><path d="M80 1000 Q260 984 440 1002"/><path d="M700 1030 Q900 1010 1100 1032"/><path d="M1340 1004 Q1540 988 1740 1006"/></g>')


if __name__ == "__main__":
    print("art for 35-36 written")
