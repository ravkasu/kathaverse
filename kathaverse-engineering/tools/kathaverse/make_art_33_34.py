"""Art for Episodes 33-34 in the cinematic look. Run from channels/kathaverse.
Ep 33 Annapurna and Shiva's empty bowl (Annapurna Devi temple, Varanasi, Uttar Pradesh)
Ep 34 Lord Jagannath and the closed door (Jagannath temple, Puri, Odisha)
The grown-up figures come from cinematic_cast.py (this adds c-carpenter there); here are the props, the three
deities of Puri and the backgrounds. Plain flat shapes: the renderer rounds and lights them."""
import random
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def svg(folder, name, w, h, note, body):
    (folder / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n  <!-- {note} -->\n{body}\n</svg>\n')


def bg(name, note, body):
    svg(B, name, 1920, 1080, note, body)


def rice(cx, cy, w, h=None):
    """A heap of rice: one mound with small grains on it. Over 40 shapes in the group, so the renderer lights it as one object."""
    h = h or w * .30
    rng = random.Random(5)
    grains = []
    while len(grains) < 150:
        u, v = rng.uniform(-1, 1), rng.uniform(-.25, 1)
        if v < .93 * (1 - u * u) ** .8:
            g = w * .018
            grains.append(f'<ellipse cx="{cx + u * w / 2:.0f}" cy="{cy - v * h:.0f}" rx="{g * 1.9:.1f}" ry="{g:.1f}" transform="rotate({rng.randint(0, 170)} {cx + u * w / 2:.0f} {cy - v * h:.0f})" fill="{rng.choice(("#fffaf0", "#e6dcc6", "#f4ead6"))}"/>')
    return (f'<g><path d="M{cx - w / 2:.0f} {cy} C{cx - w * .36:.0f} {cy - h * .9:.0f} {cx - w * .16:.0f} {cy - h * 1.1:.0f} {cx} {cy - h * 1.1:.0f} C{cx + w * .16:.0f} {cy - h * 1.1:.0f} {cx + w * .36:.0f} {cy - h * .9:.0f} {cx + w / 2:.0f} {cy} Q{cx} {cy + h * .5:.0f} {cx - w / 2:.0f} {cy}Z" fill="#f2e8d4"/>'
            + "".join(grains) + "</g>")


# ---------------------------------------------------------------- Ep 33 props
def pot(x, y, k, col="#b8763a", full=False):
    steam = ""
    top = rice(0, -192, 216, 74) if full else '<ellipse cx="0" cy="-196" rx="104" ry="24" fill="#1c100a"/>'
    return (f'<g transform="translate({x} {y}) scale({k})">{steam}<path d="M-150 -90 C-160 -170 -110 -196 -104 -206 L104 -206 C110 -196 160 -170 150 -90 C140 -20 80 0 0 0 C-80 0 -140 -20 -150 -90Z" fill="{col}"/>'
            f'{top}<path d="M-118 -196 Q0 -164 118 -196 L118 -178 Q0 -146 -118 -178Z" fill="{col}"/></g>')


svg(C, "empty-pots", 900, 330, "Three empty cooking pots, one lying on its side.",
    pot(200, 320, 1.0, "#9a6a44") + pot(520, 320, 1.25, "#8a5a3a")
    + '<g transform="translate(790 214) rotate(82)">' + pot(0, 90, .72, "#a87850") + "</g>")
svg(C, "rice-pots", 1100, 400, "Big brass pots full of hot rice.",
    pot(210, 390, 1.2, "#c88a34", True) + pot(560, 390, 1.55, "#d89a3a", True) + pot(900, 390, 1.2, "#c88a34", True))
svg(C, "bowl-empty", 600, 330, "The empty begging bowl.",
    '<path d="M40 120 C50 270 170 320 300 320 C430 320 550 270 560 120 Q300 190 40 120Z" fill="#a8652f"/>'
    '<ellipse cx="300" cy="120" rx="262" ry="54" fill="#6a3a1c"/><ellipse cx="300" cy="128" rx="226" ry="38" fill="#24130a"/>')
svg(C, "bowl-rice", 600, 400, "The same bowl, full of rice.",
    '<path d="M40 190 C50 340 170 390 300 390 C430 390 550 340 560 190 Q300 260 40 190Z" fill="#a8652f"/>'
    '<ellipse cx="300" cy="190" rx="262" ry="54" fill="#6a3a1c"/>'
    + rice(300, 190, 470, 140)
    + '<path d="M300 196 Q230 176 236 120 Q290 130 300 196Z" fill="#4f9a4a"/>')


# ---------------------------------------------------------------- Ep 34: the three deities, first as bare carved wood, then painted
def deity(kind, painted=True):
    """One of the three deities of Puri, centred on x=0, standing on y=0. No hands, no feet, great round eyes."""
    face = {"jagannath": "#1c1a20", "balabhadra": "#f4efe4", "subhadra": "#f0b83a"}[kind]
    robe = {"jagannath": "#e8a024", "balabhadra": "#2f6fae", "subhadra": "#c8283a"}[kind]
    gold, dark = "#e2a63c", "#120c0c"
    if not painted:
        face = robe = "#b98450"
        gold = "#a06c3c"
    small = kind == "subhadra"
    k = .80 if small else 1.0
    o = [f'<path d="M-214 0 C-222 -160 -220 -300 -206 -420 L206 -420 C220 -300 222 -160 214 0Z" fill="{robe}"/>']
    if painted:
        o += [f'<path d="M-216 -36 L216 -36 L214 0 L-214 0Z" fill="{gold}"/>', f'<path d="M-46 -372 L46 -372 L62 -40 L-62 -40Z" fill="{gold}"/>']
    else:
        o += [f'<path d="M{x} -330 L{x + 12} -330 L{x + 20} -30 L{x - 4} -30Z" fill="#8a5a32"/>' for x in (-120, -10, 100)]
    if not small:                                                          # the arms are only begun: two short stumps
        o += [f'<path d="M{s * 170} -440 L{s * 306} -462 Q{s * 340} -412 {s * 306} -356 L{s * 170} -310Z" fill="{face}"/>' for s in (-1, 1)]
        if painted:
            o += [f'<path d="M{s * 258} -454 L{s * 286} -458 L{s * 286} -348 L{s * 258} -340Z" fill="{gold}"/>' for s in (-1, 1)]
    o.append(f'<path d="M-226 -540 C-236 -640 -224 -740 -176 -776 Q0 -812 176 -776 C224 -740 236 -640 226 -540 C216 -430 130 -372 0 -372 C-130 -372 -216 -430 -226 -540Z" fill="{face}"/>')
    e = []
    for x in (-98, 98):
        if painted and kind == "jagannath":
            e.append(f'<circle cx="{x}" cy="-590" r="88" fill="#d8322a"/><circle cx="{x}" cy="-590" r="76" fill="#fbf6ea"/><circle cx="{x}" cy="-590" r="40" fill="{dark}"/><circle cx="{x - 12}" cy="-604" r="10" fill="#fff"/>')
        elif painted:
            rx, ry = (84, 58) if small else (86, 66)
            e.append(f'<ellipse cx="{x}" cy="-590" rx="{rx}" ry="{ry}" fill="{dark}"/><ellipse cx="{x}" cy="-590" rx="{rx - 12}" ry="{ry - 12}" fill="#fbf6ea"/><circle cx="{x}" cy="-590" r="32" fill="{dark}"/><circle cx="{x - 10}" cy="-602" r="8" fill="#fff"/>')
        else:
            r = 84 if not small else 70
            e.append(f'<circle cx="{x}" cy="-590" r="{r}" fill="#6a4022"/><circle cx="{x}" cy="-590" r="{r - 12}" fill="#d6a670"/><circle cx="{x}" cy="-590" r="36" fill="#4a2a14"/>')
    lip = "#e03a2e" if painted else "#5a3218"
    e.append(f'<path d="M-150 -484 Q0 -396 150 -484 Q0 -428 -150 -484Z" fill="{lip}"/>' if painted else f'<path d="M-124 -470 Q0 -424 124 -470 Q0 -438 -124 -470Z" fill="{lip}"/>')
    nose = "#6a4022" if not painted else {"jagannath": "#e03a2e", "balabhadra": "#c8283a", "subhadra": "#c8283a"}[kind]
    if painted:
        e.append(f'<path d="M0 -556 Q18 -516 0 -506 Q-18 -516 0 -556Z" fill="{nose}"/>')
    if painted:
        e.append('<path d="M-22 -770 L-14 -690 Q0 -668 14 -690 L22 -770 L8 -770 L4 -694 L-4 -694 L-8 -770Z" fill="#fbf6ea"/>' if kind != "balabhadra"
                 else '<path d="M-22 -770 L-14 -690 Q0 -668 14 -690 L22 -770 L8 -770 L4 -694 L-4 -694 L-8 -770Z" fill="#d8322a"/>')
        e.append('<circle cx="0" cy="-676" r="11" fill="#fff4cf"/>')
    o.append('<g id="face-raw" opacity="1">' + "".join(e) + "</g>")
    if painted:                                                            # crown and a garland of flowers and tulsi
        o.append(f'<path d="M-170 -742 Q0 -860 170 -742 L150 -830 L96 -800 L62 -890 L0 -960 L-62 -890 L-96 -800 L-150 -830Z" fill="{gold}"/><circle cx="0" cy="-846" r="22" fill="#c8281e"/>')
        o.append("<g>" + "".join(f'<circle cx="{-170 + i * 340 / 18:.0f}" cy="{-376 + 230 * 4 * (i / 18) * (1 - i / 18):.0f}" r="19" fill="{("#f0902a", "#fff4e0", "#4f9a4a")[i % 3]}"/>' for i in range(19)) + "</g>")
    return f'<g transform="scale({k})">' + "".join(o) + "</g>"


def trio(painted):
    seat = "#8a6a4a" if not painted else "#c89a3a"
    place = lambda kind, x: f'<g transform="translate({x} 985)">{deity(kind, painted)}</g>'
    return (f'<path d="M40 985 L1760 985 L1800 1100 L0 1100Z" fill="{seat}"/><path d="M20 1060 L1780 1060 L1800 1100 L0 1100Z" fill="{"#6a4a30" if not painted else "#a87420"}"/>'
            + place("balabhadra", 370) + place("subhadra", 900) + place("jagannath", 1430))


NOTE = "Drawn with respect, simplified from the well-known forms at Puri."
svg(C, "puri-trio", 1800, 1110, f"Balabhadra, Subhadra and Jagannath on their altar. {NOTE}", trio(True))
svg(C, "puri-trio-wood", 1800, 1110, f"The same three as the king found them: bare neem wood, unfinished. {NOTE}", trio(False))
svg(C, "jagannath", 760, 1000, f"Lord Jagannath: dark face, great round eyes, arms only begun. {NOTE}", f'<g transform="translate(380 990)">{deity("jagannath")}</g>')
svg(C, "daru-log", 1200, 320, "The sacred log that floated in from the sea, marked with conch, wheel, mace and lotus.",
    '<path d="M90 90 L1080 60 Q1150 150 1080 262 L90 250 Q30 170 90 90Z" fill="#a86c3c"/>'
    '<ellipse cx="1090" cy="160" rx="62" ry="102" fill="#d8a468"/><ellipse cx="1090" cy="160" rx="40" ry="68" fill="#b98450"/><ellipse cx="1090" cy="160" rx="18" ry="32" fill="#d8a468"/>'
    '<path d="M150 128 Q500 104 960 100 L960 110 Q500 116 150 140Z" fill="#7a4a26"/><path d="M140 206 Q500 222 960 210 L960 220 Q500 234 140 218Z" fill="#7a4a26"/>'
    '<g id="face-raw" opacity="1" stroke="#ffd98a" stroke-width="9" fill="none"><circle cx="330" cy="168" r="34"/><path d="M330 134 L330 202 M296 168 L364 168 M306 144 L354 192 M354 144 L306 192"/>'
    '<path d="M500 200 Q470 160 510 136 Q556 134 552 172 Q540 200 500 200 M512 160 Q530 156 530 174"/><path d="M700 200 L700 158"/><circle cx="700" cy="146" r="18"/><path d="M860 200 Q820 180 830 144 Q856 156 860 200 Q864 156 890 144 Q900 180 860 200"/></g>')

# ---------------------------------------------------------------- backgrounds, Ep 33
bare = lambda x, y, k: (f'<g transform="translate({x} {y}) scale({k})" stroke="#5a4230" fill="none" stroke-linecap="round"><path d="M0 0 Q-8 -140 4 -260" stroke-width="30"/>'
                        '<path d="M2 -170 Q-70 -230 -100 -330 M4 -210 Q70 -260 96 -350 M4 -256 Q-20 -330 -8 -400" stroke-width="16"/><path d="M-60 -250 Q-120 -270 -150 -320 M60 -272 Q120 -290 150 -340" stroke-width="9"/></g>')
cracks = "".join(f'<path d="M{x} {y} l{60 + i % 3 * 20} {18 + i % 2 * 16} l{50 - i % 4 * 12} {-20 + i % 3 * 24} M{x + 60} {y + 26} l{-20 + i % 3 * 18} 44"/>' for i, (x, y) in enumerate(
    [(80, 800), (320, 860), (560, 790), (800, 880), (1050, 800), (1290, 870), (1540, 800), (1720, 880), (160, 980), (460, 1000), (760, 990), (1120, 980), (1420, 990), (1640, 1010)]))
bg("dry-village", "A village in the great hunger: cracked fields, bare trees, a cold hearth.",
   '<defs><linearGradient id="dv" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#c8a070"/><stop offset="100%" stop-color="#f0d4a0"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#dv)"/>'
   '<circle cx="1480" cy="230" r="86" fill="#fff0c0"/><path d="M0 640 Q500 560 1000 630 Q1500 580 1920 650 L1920 1080 L0 1080Z" fill="#b08a5c"/><path d="M0 720 Q960 680 1920 730 L1920 1080 L0 1080Z" fill="#a07a4e"/>'
   f'<g stroke="#5e4228" stroke-width="7" fill="none" stroke-linecap="round">{cracks}</g>'
   '<g transform="translate(400 730)"><rect x="-150" y="-170" width="300" height="170" fill="#b98a5c"/><path d="M-200 -160 L0 -320 L200 -160Z" fill="#7a5a38"/><path d="M-40 0 L-40 -100 Q0 -130 40 -100 L40 0Z" fill="#3a2618"/></g>'
   '<g transform="translate(1500 710) scale(.8)"><rect x="-150" y="-170" width="300" height="170" fill="#a87c50"/><path d="M-200 -160 L0 -320 L200 -160Z" fill="#6a4c30"/><path d="M-40 0 L-40 -100 Q0 -130 40 -100 L40 0Z" fill="#3a2618"/></g>'
   + bare(960, 760, 1.05) + bare(130, 760, .8) + bare(1780, 780, 1.0))


def shikhara(x, y, k, col, flag="#e8762a"):
    return (f'<g transform="translate({x} {y}) scale({k})"><rect x="-110" y="-150" width="220" height="150" fill="{col}"/><path d="M-44 0 L-44 -84 Q0 -128 44 -84 L44 0Z" fill="#3a2016"/>'
            f'<path d="M-120 -150 C-112 -330 -50 -450 0 -520 C50 -450 112 -330 120 -150Z" fill="{col}"/><path d="M-60 -156 C-56 -320 -26 -430 0 -500 C26 -430 56 -320 60 -156Z" fill="#00000022"/>'
            f'<rect x="-130" y="-164" width="260" height="22" fill="#e2b46a"/><circle cx="0" cy="-528" r="18" fill="#e2a63c"/><path d="M0 -540 L0 -640" stroke="#6a4424" stroke-width="8"/><path d="M0 -640 L78 -616 L0 -590Z" fill="{flag}"/></g>')


steps = "".join(f'<rect x="0" y="{690 + i * 44}" width="1920" height="44" fill="{("#c8a878", "#b08e60")[i % 2]}"/>' for i in range(9))
lamps = "".join(f'<path d="M{x} {y} q18 22 0 34 q-18 -12 0 -34Z" fill="#ffc24a"/>' for x, y in ((180, 700), (420, 744), (700, 700), (1240, 700), (1500, 744), (1760, 700)))
bg("kashi-ghat", "The ghats of Kashi by the Ganga, temple spires and small lamps on the steps.",
   '<defs><linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7ab0d8"/><stop offset="100%" stop-color="#f8dcb0"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#kg)"/>'
   '<circle cx="1420" cy="250" r="78" fill="#fff4d0"/>' + shikhara(300, 700, .92, "#c87a4a") + shikhara(660, 700, .66, "#d89a60") + shikhara(1640, 700, 1.0, "#c06a40") + shikhara(1290, 700, .6, "#d8a068")
   + '<g fill="#c89a6a"><rect x="0" y="520" width="150" height="180"/><rect x="440" y="560" width="130" height="140"/><rect x="780" y="590" width="380" height="110"/><rect x="1400" y="570" width="110" height="130"/><rect x="1790" y="500" width="130" height="200"/></g>'
   '<g fill="#4a2c1a"><rect x="40" y="570" width="44" height="66" rx="20"/><rect x="484" y="600" width="38" height="56" rx="18"/><rect x="840" y="622" width="40" height="56" rx="18"/><rect x="950" y="622" width="40" height="56" rx="18"/><rect x="1060" y="622" width="40" height="56" rx="18"/><rect x="1838" y="560" width="42" height="66" rx="20"/></g>'
   + steps + lamps)

arch = lambda x: f'<path d="M{x - 130} 700 L{x - 130} 380 Q{x} 230 {x + 130} 380 L{x + 130} 700Z" fill="#4a2e20"/><path d="M{x - 130} 700 L{x - 130} 380 Q{x} 230 {x + 130} 380 L{x + 130} 700" fill="none" stroke="#c89a62" stroke-width="18"/>'
fire = lambda x: (f'<g transform="translate({x} 770)"><rect x="-120" y="-70" width="240" height="90" fill="#7a5238"/><path d="M-60 20 L-60 -20 Q0 -56 60 -20 L60 20Z" fill="#1c0e08"/>'
                  '<path d="M-36 16 Q-50 -30 -14 -58 Q-10 -30 4 -74 Q44 -30 34 16Z" fill="#ff8a2a"/><path d="M-16 16 Q-22 -14 2 -36 Q24 -10 16 16Z" fill="#ffe08a"/></g>')
bg("kashi-kitchen", "Annapurna's kitchen in Kashi: stone arches, hanging lamps, cooking fires and brass pots.",
   '<rect width="1920" height="1080" fill="#a87a52"/>' + "".join(f'<path d="M0 {y} L1920 {y}" stroke="#8a6040" stroke-width="5"/>' for y in range(90, 760, 90))
   + arch(330) + arch(960) + arch(1590) + '<path d="M860 700 L860 420 Q960 320 1060 420 L1060 700Z" fill="#f0b45a"/>'
   + "".join(f'<rect x="{x}" y="0" width="84" height="760" fill="#b98a5e"/><rect x="{x - 14}" y="40" width="112" height="34" fill="#d8aa70"/><rect x="{x - 14}" y="716" width="112" height="44" fill="#d8aa70"/>' for x in (0, 602, 1234, 1836))
   + "".join(f'<path d="M{x} 0 L{x} 170" stroke="#6a4424" stroke-width="6"/><path d="M{x - 44} 170 L{x + 44} 170 L{x + 24} 204 L{x - 24} 204Z" fill="#e2a63c"/><path d="M{x} 122 Q{x + 20} 152 {x} 170 Q{x - 20} 152 {x} 122Z" fill="#ffc24a"/>' for x in (330, 960, 1590))
   + '<rect y="760" width="1920" height="320" fill="#8a5e40"/>' + "".join(f'<path d="M{960 + (x - 960) * .6:.0f} 760 L{x} 1080" stroke="#6e4830" stroke-width="5"/>' for x in range(-600, 2600, 320))
   + fire(330) + fire(1590) + f'<g transform="translate(330 702) scale(.62)">{pot(0, 0, 1, "#c88a34", True)}</g><g transform="translate(1590 702) scale(.62)">{pot(0, 0, 1, "#c88a34", True)}</g>')

bg("annapurna-mandir", "Annapurna Devi temple, Varanasi (illustrated): red stone, carved pillars, a tall spire, close by Kashi Vishwanath's golden spires.",
   '<defs><linearGradient id="am" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#86b8dc"/><stop offset="100%" stop-color="#fbe2b8"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#am)"/>'
   + shikhara(330, 800, .95, "#e2b040") + shikhara(560, 800, .7, "#e2b040")
   + '<g fill="#d0a274"><rect x="0" y="520" width="190" height="300"/><rect x="1680" y="470" width="240" height="350"/></g><g fill="#4a2c1a"><rect x="60" y="590" width="50" height="80" rx="24"/><rect x="1770" y="550" width="56" height="90" rx="26"/></g>'
   + '<g transform="translate(1120 800)"><path d="M-150 -330 C-140 -540 -60 -670 0 -740 C60 -670 140 -540 150 -330Z" fill="#b84a34"/><path d="M-74 -330 C-70 -520 -30 -640 0 -710 C30 -640 70 -520 74 -330Z" fill="#cc6246"/>'
   '<circle cx="0" cy="-750" r="22" fill="#e2a63c"/><path d="M0 -766 L0 -860" stroke="#6a4424" stroke-width="8"/><path d="M0 -860 L88 -834 L0 -806Z" fill="#e8762a"/>'
   '<rect x="-360" y="-300" width="720" height="300" fill="#c05840"/><rect x="-390" y="-338" width="780" height="44" fill="#d8784e"/><rect x="-390" y="-20" width="780" height="40" fill="#d8784e"/>'
   + "".join(f'<path d="M{x - 52} -20 L{x - 52} -180 Q{x} -250 {x + 52} -180 L{x + 52} -20Z" fill="#4a1c14"/>' for x in (-250, -125, 0, 125, 250))
   + "".join(f'<rect x="{x - 9}" y="-294" width="18" height="276" fill="#e08a5e"/>' for x in (-312, -188, -62, 62, 188, 312))
   + '<path d="M0 -150 Q16 -126 0 -110 Q-16 -126 0 -150Z" fill="#ffc24a"/></g><rect y="800" width="1920" height="280" fill="#b99468"/>'
   + "".join(f'<path d="M0 {y} L1920 {y}" stroke="#9a784e" stroke-width="5"/>' for y in (850, 910, 990)))

bg("green-fields", "The fields green again after the hunger: rice, trees, a river and a small house.",
   '<defs><linearGradient id="gf" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8ac4e4"/><stop offset="100%" stop-color="#fdeabc"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#gf)"/>'
   '<circle cx="480" cy="300" r="90" fill="#fff4cc"/><path d="M0 600 Q500 520 1000 590 Q1500 530 1920 610 L1920 820 L0 820Z" fill="#7aa85a"/><path d="M900 600 Q1000 660 860 740 Q760 800 900 830 L1140 830 Q960 780 1060 720 Q1140 660 1000 596Z" fill="#6ab4dc"/>'
   '<g transform="translate(1480 710)"><rect x="-150" y="-170" width="300" height="170" fill="#d8a874"/><path d="M-200 -160 L0 -320 L200 -160Z" fill="#a8743e"/><path d="M-40 0 L-40 -100 Q0 -130 40 -100 L40 0Z" fill="#4a2c1a"/></g>'
   '<g fill="#4f8a44"><circle cx="160" cy="560" r="120"/><circle cx="290" cy="610" r="84"/><circle cx="1790" cy="560" r="120"/></g><g fill="#6a4628"><rect x="150" y="640" width="30" height="120"/><rect x="1776" y="640" width="30" height="120"/></g>'
   '<path d="M0 760 Q960 720 1920 770 L1920 1080 L0 1080Z" fill="#8abf56"/>'
   + "".join(f'<path d="M{x} {860 + i % 3 * 60} q-10 -50 -30 -66 M{x} {860 + i % 3 * 60} q0 -56 4 -80 M{x} {860 + i % 3 * 60} q12 -50 34 -62" stroke="#4f8a3a" stroke-width="8" fill="none" stroke-linecap="round"/>' for i, x in enumerate(range(60, 1920, 110))))

# ---------------------------------------------------------------- backgrounds, Ep 34
planks = "".join(f'<path d="M{x} 250 L{x} 860" stroke="#4a2a16" stroke-width="7"/>' for x in (800, 880, 1040, 1120))
bg("workshop-door", "Outside the closed workshop: a stone wall, one great wooden door, two lamps.",
   '<rect width="1920" height="1080" fill="#9a8468"/>' + "".join(f'<path d="M0 {y} L1920 {y}" stroke="#7a6650" stroke-width="6"/>' for y in range(100, 860, 100))
   + "".join(f'<path d="M{x + (j % 2) * 120} {y} L{x + (j % 2) * 120} {y + 100}" stroke="#7a6650" stroke-width="6"/>' for j, y in enumerate(range(0, 860, 100)) for x in range(60, 1920, 240))
   + '<path d="M650 860 L650 300 Q960 90 1270 300 L1270 860Z" fill="#c8a878"/><path d="M710 860 L710 330 Q960 160 1210 330 L1210 860Z" fill="#7a4826"/>' + planks
   + '<path d="M960 226 L960 860" stroke="#2c1608" stroke-width="12"/><g fill="#a87434"><rect x="710" y="400" width="500" height="28"/><rect x="710" y="740" width="500" height="28"/></g>'
   + "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="#e2a63c"/>' for x in (750, 840, 920, 1000, 1080, 1170) for y in (414, 754))
   + '<g fill="none" stroke="#e2a63c" stroke-width="15"><circle cx="912" cy="590" r="36"/><circle cx="1008" cy="590" r="36"/></g>'
   + "".join(f'<path d="M{x - 10} 470 L{x + 10} 470 L{x + 10} 560 L{x - 10} 560Z" fill="#6a4424"/><path d="M{x - 46} 440 L{x + 46} 440 L{x + 24} 478 L{x - 24} 478Z" fill="#e2a63c"/><path d="M{x} 366 Q{x + 28} 412 {x} 440 Q{x - 28} 412 {x} 366Z" fill="#ffc24a"/>' for x in (500, 1420))
   + '<rect y="860" width="1920" height="220" fill="#7e6a50"/><path d="M600 860 L1320 860 L1400 940 L520 940Z" fill="#a89070"/>')
shav = "".join(f'<path d="M{x} {y} q24 -26 44 -4 q8 22 -16 20" stroke="#e0b47c" stroke-width="10" fill="none" stroke-linecap="round"/>' for x, y in (
    (200, 940), (420, 1000), (640, 930), (880, 1010), (1100, 950), (1340, 1000), (1560, 940), (1720, 1010), (300, 1040), (1240, 1050)))
bg("workshop-inside", "Inside the workshop: bare stone, one high window of light, wood shavings, tools left on the floor.",
   '<rect width="1920" height="1080" fill="#6e5c4a"/>' + "".join(f'<path d="M0 {y} L1920 {y}" stroke="#564636" stroke-width="6"/>' for y in range(90, 840, 110))
   + '<g fill="#8a745c"><rect x="60" y="0" width="100" height="840"/><rect x="1760" y="0" width="100" height="840"/></g>'
   '<path d="M860 360 L860 180 Q960 90 1060 180 L1060 360Z" fill="#fff0c4"/><path d="M860 360 L860 180 Q960 90 1060 180 L1060 360Z" fill="none" stroke="#a88c68" stroke-width="18"/>'
   '<path d="M864 366 L1056 366 L1420 840 L500 840Z" fill="#fff0c4" opacity=".16"/><rect y="840" width="1920" height="240" fill="#7a6048"/>' + shav
   + '<g transform="translate(330 900) rotate(12)"><rect x="-90" y="-9" width="180" height="18" fill="#8a5a30"/><rect x="60" y="-40" width="54" height="80" fill="#a8764a"/></g><g transform="translate(1600 900) rotate(-20)"><rect x="-80" y="-8" width="110" height="16" fill="#8a5a30"/><path d="M30 -14 L110 -8 L110 8 L30 14Z" fill="#c8d0d4"/></g>')


def deul(x, y, k):
    """The curved spire of Puri with its wheel (Nila Chakra) and flag."""
    ribs = "".join(f'<path d="M{a} -40 C{a * 1.0:.0f} -420 {a * .8:.0f} -620 {a * .5:.0f} -730" stroke="#b08c66" stroke-width="9" fill="none"/>' for a in (-120, -60, 0, 60, 120))
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-190 0 C-196 -380 -170 -620 -96 -740 L96 -740 C170 -620 196 -380 190 0Z" fill="#e0c8a4"/>{ribs}'
            '<ellipse cx="0" cy="-762" rx="118" ry="34" fill="#cbb08a"/><path d="M-60 -780 Q0 -850 60 -780Z" fill="#e0c8a4"/><circle cx="0" cy="-880" r="44" fill="none" stroke="#7a98b0" stroke-width="15"/>'
            '<path d="M0 -924 L0 -836 M-44 -880 L44 -880 M-31 -911 L31 -849 M31 -911 L-31 -849" stroke="#7a98b0" stroke-width="7"/><path d="M0 -924 L0 -1010" stroke="#6a4424" stroke-width="8"/><path d="M0 -1010 Q90 -1000 170 -950 Q90 -950 0 -930Z" fill="#d8322a"/></g>')


hall = lambda x, y, w, h: "".join(f'<rect x="{x - w * (1 - i * .16) / 2:.0f}" y="{y - h * .5 - i * h * .13:.0f}" width="{w * (1 - i * .16):.0f}" height="{h * .11:.0f}" fill="{("#d8bc94", "#c4a67e")[i % 2]}"/>' for i in range(5)) + f'<rect x="{x - w * .46:.0f}" y="{y - h * .5:.0f}" width="{w * .92:.0f}" height="{h * .5:.0f}" fill="#d8bc94"/>'
bg("puri-temple", "Jagannath temple, Puri, Odisha (illustrated): the tall curved spire with its wheel and flag, stepped halls, the lion gate, the sea behind.",
   '<defs><linearGradient id="pt" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7ab6de"/><stop offset="100%" stop-color="#fde6bc"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#pt)"/>'
   '<circle cx="420" cy="280" r="84" fill="#fff4cc"/><rect y="690" width="1920" height="90" fill="#4f9ac0"/><path d="M0 770 L1920 770 L1920 1080 L0 1080Z" fill="#d8bc8a"/>'
   + deul(1180, 800, .74) + hall(880, 800, 330, 400) + hall(640, 800, 260, 300) + hall(450, 800, 200, 230)
   + '<rect x="0" y="720" width="1920" height="110" fill="#c89a72"/><rect x="0" y="704" width="1920" height="24" fill="#e2bc92"/>'
   '<g transform="translate(960 830)"><rect x="-120" y="-210" width="240" height="210" fill="#d8a070"/><path d="M-56 0 L-56 -110 Q0 -160 56 -110 L56 0Z" fill="#3a2016"/><path d="M-150 -210 L150 -210 L96 -270 L-96 -270Z" fill="#c07850"/><path d="M-104 -270 L104 -270 L56 -320 L-56 -320Z" fill="#d8a070"/><circle cx="0" cy="-332" r="14" fill="#e2a63c"/></g>'
   '<path d="M820 830 L1100 830 L1420 1080 L500 1080Z" fill="#c4a472"/>')


def rath(x, y, k, cloth, wheels):
    w = "".join(f'<g transform="translate({a} -46)"><circle r="50" fill="#8a5230"/><circle r="36" fill="#d8a45e"/><path d="M0 -44 L0 44 M-44 0 L44 0 M-31 -31 L31 31 M31 -31 L-31 31" stroke="#8a5230" stroke-width="8"/><circle r="12" fill="#c8322a"/></g>' for a in wheels)
    st = "".join(f'<path d="M{a} -290 L{a + 34} -290 L{a * .16 + 5:.0f} -640 L{a * .16:.0f} -640Z" fill="{cloth}"/>' for a in (-170, -102, -34, 34, 102, 136))
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-170 -290 L170 -290 Q90 -480 34 -640 L-34 -640 Q-90 -480 -170 -290Z" fill="#c8242c"/>{st}<path d="M-190 -290 L190 -290 L176 -258 L-176 -258Z" fill="#e2a63c"/>'
            '<rect x="-150" y="-260" width="300" height="130" fill="#6a2a1a"/><g fill="#e2a63c"><rect x="-160" y="-260" width="22" height="130"/><rect x="138" y="-260" width="22" height="130"/><rect x="-60" y="-260" width="16" height="130"/><rect x="44" y="-260" width="16" height="130"/></g>'
            f'<rect x="-200" y="-134" width="400" height="56" fill="#b8702e"/><circle cx="0" cy="-656" r="22" fill="#e2a63c"/><path d="M0 -676 L0 -750" stroke="#6a4424" stroke-width="7"/><path d="M0 -750 L80 -728 L0 -704Z" fill="{cloth}"/>{w}</g>')


crowd = "".join(f'<g transform="translate({x} {y})"><path d="M-34 70 Q-34 0 0 0 Q34 0 34 70Z" fill="{("#c8702a", "#b83a4a", "#d8c49a", "#3a7a6a", "#c89a34")[i % 5]}"/><circle cy="-20" r="24" fill="{("#8a5230", "#a8683e")[i % 2]}"/><path d="M-24 -24 Q0 -58 24 -24Z" fill="#20140f"/></g>'
                for i, (x, y) in enumerate([(x + (j % 2) * 34, 930 + j * 70) for j in range(2) for x in range(30, 1960, 74)]))
bg("puri-rath", "Rath Yatra on the Grand Road at Puri (illustrated): three great chariots, the temple behind, people all along the road.",
   '<defs><linearGradient id="pr" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#86bce0"/><stop offset="100%" stop-color="#fdeac4"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#pr)"/>'
   + deul(960, 760, .56) + '<rect y="720" width="1920" height="360" fill="#d0b080"/><rect y="640" width="620" height="110" fill="#c89a72"/><rect x="1300" y="640" width="620" height="110" fill="#c89a72"/>'
   + rath(420, 920, 1.0, "#1f7a50", (-140, -48, 48, 140)) + rath(960, 920, .92, "#20202a", (-140, -48, 48, 140)) + rath(1500, 920, 1.06, "#e8b02a", (-140, -48, 48, 140)) + f"<g>{crowd}</g>")

if __name__ == "__main__":
    print("art for 33-34 written")
