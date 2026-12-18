"""Art for Episodes 21-22. Run from channels/kathaverse.
Ep 21 Ekalavya, the student who learned alone (Eklavya temple, Khandsa, Gurugram)
Ep 22 Savitri and Satyavan (the Great Banyan, Howrah, and the Vat Savitri tradition)
Characters are respectful recolours of existing art; props and backgrounds are new flat SVGs."""
import re
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    return s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)


def cut(s, start, end):
    """Remove the art between two comment markers (start included, end kept)."""
    i, j = s.find(start), s.find(end)
    assert i != -1 and j > i, (start, end)
    return s[:i] + s[j:]


def put(name, svg):
    (C / f"{name}.svg").write_text(svg)


def lying(src, name, comment):
    """The same art lying down, eyes closed (as lakshmana-resting)."""
    s = (C / f"{src}.svg").read_text()
    inner = s[s.find(">", s.find("<svg")) + 1:s.rfind("</svg>")]
    inner = inner.replace('id="eyes-open"', 'id="eyes-open-hidden" opacity="0"')
    put(name, f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 620" width="900" height="620">
  <!-- {comment} -->
  <ellipse cx="450" cy="580" rx="440" ry="34" fill="#6a8a3a" opacity="0.45"/>
  <g transform="translate(25 680) rotate(-90) scale(0.94)">{inner}</g>
</svg>
""")


# ---- Ekalavya: a forest boy-archer of the Nishada people. Darker skin, deer-hide brown dhoti,
#      leaf-green sash, bead necklace, a peacock feather in his hair. Recolour of Manikandan.
eka = recolour("manikandan", {"#c98a5a": "#9a6038", "#b47a4c": "#84502c", "#3a6fd8": "#9a7444", "#2450a8": "#6f4e26",
                              "#ff8c1a": "#3f8a45", "#ffe27a": "#e9d9a8", "#d79a1e": "#b89a5a", "#b5791a": "#7a5a2a"},
               "Ekalavya: a young forest archer of the Nishada people, deer-hide dhoti, leaf sash, a peacock feather in his hair. Drawn with respect.")
eka = eka.replace("</svg>", """  <!-- peacock feather in his hair -->
  <path d="M318 140 Q350 70 336 10" stroke="#3a6a3a" stroke-width="6" fill="none"/>
  <ellipse cx="338" cy="24" rx="20" ry="30" fill="#1f7a6a"/><ellipse cx="338" cy="28" rx="11" ry="16" fill="#2f5fbf"/><circle cx="338" cy="30" r="6" fill="#1d1410"/>
</svg>""")
put("ekalavya", eka)

# ---- Guru Drona: the great archery teacher, white beard, white and maroon shawl. Recolour of seated Vyasa.
put("drona", recolour("vyasa", {"#ffa53d": "#8a2a3a", "#e07a12": "#6a1f2a", "#a8804f": "#7a6a5a"},
                      "Guru Drona, the great archery teacher: white beard, maroon shawl, seated. Drawn with respect."))

# ---- The clay statue of Drona that Ekalavya made in the forest: every colour turned to clay, eyes fixed.
v = (C / "vyasa.svg").read_text()
clay = ["#b07a4a", "#9a6a3e", "#c48c5a", "#8a5a34", "#d4a070"]
seen = {}
v = re.sub(r"#[0-9a-fA-F]{6}", lambda m: seen.setdefault(m.group(0).lower(), clay[len(seen) % len(clay)]), v)
v = v.replace('id="eyes-closed"', 'id="statue-eyes-closed" opacity="0"').replace('id="eyes-open"', 'id="statue-eyes"')
v = v.replace('id="mouth-open"', 'id="statue-mouth-open" opacity="0"').replace('id="mouth-closed"', 'id="statue-mouth"')
v = v.replace(v[v.find("<!--"):v.find("-->") + 3], "<!-- The clay statue of Guru Drona that Ekalavya made in the forest and practised in front of. -->", 1)
put("drona-statue", v)

# ---- Satyavan: a kind young prince living in the forest, plain cream dhoti, no crown, carrying a wood axe.
#      Recolour of Arjuna with the bow, quiver and crown taken off.
s = (C / "arjuna.svg").read_text()
s = cut(s, "<!-- quiver on the back -->", "<!-- legs -->")
s = cut(s, "<!-- the bow Gandiva -->", '<circle cx="452" cy="530"')
s = cut(s, "<!-- crown -->", '<path d="M296 186')
for a, b in {"#2f6f8f": "#e8dcc0", "#4a93b5": "#f4ecd8", "#c62f3a": "#2e8b57", "#d7263d": "#c0392b"}.items():
    s = s.replace(a, b)
s = s.replace("<!-- Arjuna, the archer prince, holding his bow Gandiva. Drawn with respect. -->",
              "<!-- Satyavan: a kind young prince living in the forest, plain cream clothes, a hair knot, carrying a wood axe. Drawn with respect. -->")
s = s.replace('<circle cx="452" cy="530"', """<!-- hair knot -->
  <circle cx="300" cy="150" r="34" fill="#1d1410"/>
  <!-- wood axe -->
  <path d="M452 360 L452 700" stroke="#8a5a2a" stroke-width="14" stroke-linecap="round"/>
  <path d="M452 380 Q510 360 520 410 Q510 450 452 440 Z" fill="#9aa4ad" stroke="#6a747d" stroke-width="4"/>
  <circle cx="452" cy="530\"""", 1)
put("satyavan", s)
lying("satyavan", "satyavan-resting", "Satyavan lying in a deep sleep, his head resting, eyes closed. Gentle, no injury.")

# ---- Savitri: a brave, clever princess. Red saree with gold border, green blouse. Recolour of Anjana.
put("savitri", recolour("anjana", {"#7fc48f": "#d9473a", "#2e8b57": "#2e6b3f", "#c48c5e": "#c08a5a"},
                        "Savitri: a brave and clever princess in a red saree with a gold border, flowers in her hair. Drawn with respect."))

# ---- Props
put("dog", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 400" width="500" height="400">
  <!-- A friendly brown village dog, facing right, mouth open as if barking. Unhurt. -->
  <ellipse cx="250" cy="380" rx="190" ry="14" fill="#000" opacity="0.15"/>
  <path d="M90 170 Q40 120 60 80" stroke="#a8703a" stroke-width="22" stroke-linecap="round" fill="none"/>
  <rect x="120" y="270" width="34" height="110" rx="14" fill="#8a5a2a"/><rect x="300" y="270" width="34" height="110" rx="14" fill="#8a5a2a"/>
  <ellipse cx="230" cy="220" rx="150" ry="80" fill="#a8703a"/>
  <rect x="160" y="270" width="34" height="110" rx="14" fill="#a8703a"/><rect x="340" y="270" width="34" height="110" rx="14" fill="#a8703a"/>
  <ellipse cx="230" cy="250" rx="90" ry="40" fill="#e8c890"/>
  <ellipse cx="380" cy="150" rx="80" ry="70" fill="#a8703a"/>
  <path d="M340 90 Q320 30 360 50 Q372 80 366 110 Z" fill="#6a4320"/>
  <path d="M430 160 Q490 150 480 180 L470 200 Q440 210 420 200 Z" fill="#e8c890"/>
  <circle cx="478" cy="162" r="11" fill="#1d1410"/>
  <g id="mouth-open"><path d="M430 196 Q460 230 476 200" fill="#8a2a2a"/></g>
  <g id="mouth-closed"><path d="M432 198 Q456 206 474 198" stroke="#6a4320" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <g id="eyes-open"><circle cx="400" cy="130" r="10" fill="#1d1410"/><circle cx="403" cy="127" r="3" fill="#fff"/></g>
  <g id="eyes-closed"><path d="M390 132 Q400 140 410 132" stroke="#1d1410" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <path d="M310 200 Q340 214 360 200" stroke="#c0392b" stroke-width="10" fill="none"/>
</svg>
""")
put("banyan", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 800" width="900" height="800">
  <!-- A great banyan (vat) tree: wide canopy, hanging aerial roots, sacred threads tied round the trunk. -->
  <ellipse cx="450" cy="785" rx="400" ry="14" fill="#000" opacity="0.15"/>
  <path d="M380 790 Q400 560 360 420 L540 420 Q500 560 520 790 Z" fill="#7a5a3a"/>
  <g stroke="#8a6a48" stroke-width="12" fill="none" stroke-linecap="round">
    <path d="M150 330 L150 790"/><path d="M240 360 L236 790"/><path d="M660 360 L664 790"/><path d="M750 330 L750 790"/>
    <path d="M300 380 L300 600"/><path d="M600 380 L600 620"/>
  </g>
  <ellipse cx="450" cy="250" rx="430" ry="170" fill="#3f7a3a"/>
  <ellipse cx="300" cy="200" rx="200" ry="120" fill="#4f9a48"/><ellipse cx="600" cy="200" rx="200" ry="120" fill="#4f9a48"/>
  <ellipse cx="450" cy="140" rx="200" ry="100" fill="#5fae55"/>
  <g stroke="#ffffff" stroke-width="6"><path d="M372 600 Q450 620 528 600"/></g>
  <g stroke="#d7263d" stroke-width="6"><path d="M374 620 Q450 640 526 620"/></g>
  <g stroke="#ffd447" stroke-width="6"><path d="M376 640 Q450 660 524 640"/></g>
</svg>
""")


def grad(i, a, b):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{a}"/><stop offset="100%" stop-color="{b}"/></linearGradient>'


def bg(name, comment, defs, body):
    (B / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">\n  <!-- {comment} -->\n  <defs>{defs}</defs>\n{body}\n</svg>\n')


def target(cx, cy, r):
    return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * k / 4:.0f}" fill="{c}"/>'
                   for k, c in ((4, "#f4f0e6"), (3, "#d7263d"), (2, "#f4f0e6"), (1, "#d7263d")))


TREES = "".join(f'<rect x="{x - 14}" y="{y}" width="28" height="{760 - y}" fill="#6a4a2a"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
                for x, y, r, c in ((90, 420, 150, "#2f6a3a"), (330, 380, 130, "#3f7a3a"), (1600, 400, 140, "#3f7a3a"), (1840, 430, 160, "#2f6a3a")))

# Drona's archery school near Hastinapura: a training ground with straw targets and a thatched hall.
bg("archery-school", "Guru Drona's archery school (illustrated): a sunny training ground, straw targets, a thatched hall, trees.",
   grad("as-sky", "#a8d8f5", "#fff6e0"),
   f"""  <rect width="1920" height="1080" fill="url(#as-sky)"/>
  {TREES}
  <path d="M0 640 Q960 610 1920 640 L1920 1080 L0 1080 Z" fill="#c8b070"/>
  <g transform="translate(620 430)"><rect x="0" y="80" width="680" height="200" fill="#e8d0a0" stroke="#a8803a" stroke-width="6"/>
    <path d="M-60 90 L340 -40 L740 90 Z" fill="#b8903a"/>{"".join(f'<rect x="{40 + k * 160}" y="90" width="24" height="190" fill="#8a5a2a"/>' for k in range(5))}</g>
  <g>{target(1420, 760, 90)}<rect x="1410" y="850" width="20" height="90" fill="#8a5a2a"/></g>
  <g>{target(1720, 740, 70)}<rect x="1712" y="810" width="16" height="80" fill="#8a5a2a"/></g>
  <path d="M0 960 Q960 930 1920 960 L1920 1080 L0 1080 Z" fill="#b89a5a"/>""")
# The forest clearing where Ekalavya practised in front of his clay statue of Drona.
bg("ekalavya-forest", "A quiet forest clearing (illustrated): tall trees, dappled light, a small grassy mound where Ekalavya practised.",
   grad("ef-sky", "#bfe6c8", "#f4fbe8"),
   f"""  <rect width="1920" height="1080" fill="url(#ef-sky)"/>
  {"".join(f'<rect x="{x - 20}" y="0" width="40" height="800" fill="#5a3f26"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in ((60, 200, 220, "#2f6a3a"), (380, 120, 200, "#3f7a3a"), (760, 80, 180, "#2f6a3a"), (1180, 90, 200, "#3f7a3a"), (1540, 140, 210, "#2f6a3a"), (1880, 200, 220, "#3f7a3a")))}
  {"".join(f'<path d="M{x} 0 L{x + 140} 0 L{x + 260} 780 L{x + 160} 780 Z" fill="#fff6c8" opacity="0.18"/>' for x in (500, 1100))}
  <path d="M0 720 Q960 660 1920 720 L1920 1080 L0 1080 Z" fill="#6fa64a"/>
  <ellipse cx="1350" cy="860" rx="300" ry="60" fill="#5f9640"/>
  {"".join(f'<path d="M{x} 1000 l12 -40 l12 40 Z" fill="#4f8a38"/>' for x in range(30, 1920, 90))}""")
# The Ekalavya temple at Khandsa village, Gurugram: a small white shrine with an orange flag, a tree and a pond.
bg("eklavya-temple", "The Ekalavya temple, Khandsa village, Gurugram, Haryana (illustrated): a small white shrine with a saffron flag, a neem tree, the city's towers far behind.",
   grad("et-sky", "#9ad0f0", "#fff4dc"),
   f"""  <rect width="1920" height="1080" fill="url(#et-sky)"/>
  {"".join(f'<rect x="{x}" y="{y}" width="{w}" height="{700 - y}" fill="#b8c4d0"/>' for x, y, w in ((80, 320, 120), (240, 260, 90), (1500, 280, 110), (1660, 340, 140), (1820, 300, 80)))}
  <path d="M0 700 Q960 670 1920 700 L1920 1080 L0 1080 Z" fill="#d8c48a"/>
  <g transform="translate(760 380)"><rect x="0" y="150" width="400" height="260" fill="#fbf6ea" stroke="#d8ccb4" stroke-width="6"/>
    <path d="M60 150 Q200 -60 340 150 Z" fill="#f4ecd8" stroke="#d8ccb4" stroke-width="6"/>
    <path d="M200 -40 L200 -120" stroke="#8a5a2a" stroke-width="6"/><path d="M200 -120 L260 -100 L200 -80 Z" fill="#f08a24"/>
    <rect x="150" y="260" width="100" height="150" rx="50" fill="#c0392b"/>
    {"".join(f'<rect x="{-40 - k * 30}" y="{410 + k * 22}" width="{480 + k * 60}" height="22" fill="#e8dcc0" stroke="#c8b890" stroke-width="3"/>' for k in range(3))}</g>
  <rect x="1360" y="430" width="34" height="300" fill="#6a4a2a"/><circle cx="1377" cy="410" r="160" fill="#4f9a48"/>
  <ellipse cx="420" cy="900" rx="260" ry="60" fill="#6aa8c8"/>""")
# A forest of banyan trees, where Satyavan and Savitri lived.
bg("banyan-forest", "A deep green forest of banyan trees with hanging roots, a little hermitage hut, afternoon light.",
   grad("bf-sky", "#cde8c0", "#fff8e0"),
   f"""  <rect width="1920" height="1080" fill="url(#bf-sky)"/>
  {"".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.45:.0f}" fill="{c}"/>' + "".join(f'<path d="M{x + d} {y + 30} L{x + d} 760" stroke="#8a6a48" stroke-width="8"/>' for d in (-r * 0.6, -r * 0.2, r * 0.3, r * 0.65)) for x, y, r, c in ((200, 260, 300, "#3f7a3a"), (1000, 200, 340, "#2f6a3a"), (1750, 270, 300, "#3f7a3a")))}
  <path d="M0 740 Q960 690 1920 740 L1920 1080 L0 1080 Z" fill="#7fae5a"/>
  <g transform="translate(1320 600)"><rect x="0" y="40" width="260" height="160" fill="#d8b888"/><path d="M-30 50 L130 -60 L290 50 Z" fill="#b8903a"/><rect x="100" y="110" width="60" height="90" fill="#7a4a2a"/></g>""")
# The Great Banyan, Howrah: one tree that looks like a whole forest.
bg("great-banyan", "The Great Banyan, Acharya Jagadish Chandra Bose Indian Botanic Garden, Howrah (illustrated): one huge canopy on thousands of prop roots, a path around it, no main trunk.",
   grad("gb-sky", "#9ad0f0", "#f4fbe8"),
   f"""  <rect width="1920" height="1080" fill="url(#gb-sky)"/>
  {"".join(f'<path d="M{x} 400 Q{x + (k % 3 - 1) * 14} 600 {x + (k % 5 - 2) * 8} {790 + (k * 37) % 50}" stroke="{("#8a6a48", "#7a5a3a", "#9a7a58")[k % 3]}" stroke-width="{(6, 14, 9, 22, 8)[k % 5]}" fill="none"/>' for k, x in enumerate(range(40, 1900, 73)))}
  {"".join(f'<path d="M{x} 400 L{x + 4} 560" stroke="#a8906a" stroke-width="3" opacity="0.8"/>' for x in range(70, 1880, 41))}
  <path d="M0 440 Q200 140 520 200 Q760 60 1000 160 Q1260 50 1480 180 Q1760 120 1920 340 L1920 480 Q960 420 0 480 Z" fill="#2f6a33"/>
  <path d="M120 360 Q400 220 700 300 Q980 200 1260 290 Q1540 220 1820 330 L1820 420 Q960 380 120 420 Z" fill="#4f9a48"/>
  <path d="M0 820 Q960 770 1920 820 L1920 1080 L0 1080 Z" fill="#8fbf5a"/>
  <path d="M0 960 Q960 900 1920 960" stroke="#e8d8a8" stroke-width="40" fill="none"/>
  <g transform="translate(1600 840)"><rect x="0" y="0" width="200" height="90" fill="#2e6b3f"/><rect x="90" y="90" width="20" height="60" fill="#5a3f26"/><text x="100" y="56" font-size="30" text-anchor="middle" fill="#fff" font-family="sans-serif">250+ yrs</text></g>""")

if __name__ == "__main__":
    print("art written")
