"""Art for Episodes 17-20. Run from channels/kathaverse.
Ep 17 Surya & Shani (Makar Sankranti, Konark) · Ep 18 Ayyappa & Vavar (Makaravilakku, Erumeli)
Ep 19 Nachiketa & Yama (Nachiketa Tal) · Ep 20 Hanuman & the Sanjeevani mountain (Dronagiri)
Most characters are respectful recolours of existing art; backgrounds are new flat SVGs."""
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment, extra_before=None):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    s = s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)
    if extra_before:
        s = s.replace("<ellipse", extra_before + "\n  <ellipse", 1)
    return s


def put(name, svg):
    (C / f"{name}.svg").write_text(svg)


# ---- Shani: Surya's son, dark-blue skin, deep blue clothes, silver crown. Calm, not scary.
put("shani", recolour("king", {"#b57a4c": "#3c4f86", "#a86f45": "#2f3f6e", "#fbf6ea": "#24305c", "#2e8b57": "#7f8fbf",
                               "#ffe27a": "#e6ebf5", "#ffd447": "#c8d0e0", "#d7263d": "#8fa0d0"},
                      "Shani, son of Surya: dark-blue skin, deep blue clothes, silver crown. Gentle and calm, drawn with respect."))
# ---- Vavar: Ayyappa's brave friend, green robe and white turban.
put("vavar", recolour("king", {"#fbf6ea": "#2e7d4f", "#ffe27a": "#ffffff", "#ffd447": "#f2f2f2", "#d7263d": "#2e7d4f",
                               "#b57a4c": "#a66f42"},
                      "Vavar, Ayyappa's brave friend: green robe, white turban. Drawn with respect."))
# ---- Lakshmana: Rama's brother, golden-skinned, same royal armour.
lak = {"#6fa8e0": "#e8b98a", "#4a82c4": "#c98c5c", "#2f6f8f": "#8a3a2a", "#4a93b5": "#b5543a"}
put("lakshmana", recolour("rama", lak, "Lakshmana, Rama's brother: golden-brown skin, red armour, bow. Drawn with respect."))
# Lakshmana resting (fallen asleep, hit by a magic arrow): the same art lying down, eyes closed.
lay = (C / "lakshmana.svg").read_text()
inner = lay[lay.find(">", lay.find("<svg")) + 1:lay.rfind("</svg>")]
inner = inner.replace('id="eyes-open"', 'id="eyes-open-hidden" opacity="0"')
put("lakshmana-resting", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 620" width="900" height="620">
  <!-- Lakshmana lying down in a deep sleep (the Shakti arrow), eyes closed, on a mat. Gentle, no wounds. -->
  <ellipse cx="450" cy="580" rx="440" ry="34" fill="#8a6a3a" opacity="0.5"/>
  <g transform="translate(25 680) rotate(-90) scale(0.94)">{inner}</g>
</svg>
""")
# ---- Nachiketa: a bright, curious boy in a yellow dhoti.
put("nachiketa", recolour("markandeya", {"#f08a24": "#ffd447", "#c0392b": "#e8a020", "#d79a1e": "#c0392b"},
                          "Nachiketa: a curious young boy, yellow dhoti, tilak. The boy who asked Yama the big questions."))
# ---- Sage Vajashravas (Nachiketa's father) and the healer Sushena: recoloured seated sage.
put("vajashravas", recolour("vyasa", {"#ffa53d": "#c0392b", "#f2f2f0": "#3a2a1a", "#d6d6d2": "#2a1a10", "#fffdf5": "#5a3a2a"},
                            "Sage Vajashravas, Nachiketa's father: seated at his fire ritual, dark beard, red shawl."))
put("sushena", recolour("vyasa", {"#ffa53d": "#3f8a45"},
                        "Sushena, the wise healer of Lanka: white beard, green shawl, knows every herb."))
# ---- Dronagiri: the herb mountain Hanuman carried, glowing with Sanjeevani plants.
g = (C / "govardhan.svg").read_text()
glow = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c8ff7a" opacity="0.85"/><circle cx="{x}" cy="{y}" r="{r * 2.2:.0f}" fill="#eaffb0" opacity="0.3"/>'
               for x, y, r in [(170, 150, 9), (260, 120, 8), (350, 140, 10), (430, 160, 8), (220, 175, 7), (310, 170, 7), (400, 125, 6)])
g = g.replace("</svg>", f"  {glow}\n</svg>").replace("<!--", "<!-- Dronagiri, the Sanjeevani herb mountain: glowing healing plants. Based on: ", 1)
put("dronagiri", g)
# ---- Props
put("kite", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 600" width="400" height="600">
  <!-- A Makar Sankranti kite (patang): bright diamond kite with a ribboned tail. -->
  <path d="M200 30 L340 200 L200 380 L60 200 Z" fill="#ff5a5f"/>
  <path d="M200 30 L340 200 L200 200 Z" fill="#ffd447"/><path d="M60 200 L200 380 L200 200 Z" fill="#ffd447"/>
  <path d="M200 30 L200 380 M60 200 L340 200" stroke="#7a3f22" stroke-width="6"/>
  <path d="M200 380 Q160 440 210 480 Q260 520 200 580" stroke="#7a3f22" stroke-width="4" fill="none"/>
  <path d="M190 450 l-30 -12 l6 26 Z M220 520 l30 -12 l-6 26 Z" fill="#2f7fd8"/>
</svg>
""")
put("til-laddoo", (C / "modak-plate.svg").read_text().replace("#fff4dc", "#c98f4a").replace("#e0c48a", "#a8703a")
    .replace("A plate piled high with sweet modaks.", "A plate of til-gul laddoos: sesame and jaggery sweets for Sankranti."))
put("makara-jyothi", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- The Makara star / Makaravilakku light: a soft glowing star. -->
  <circle cx="200" cy="200" r="190" fill="#fff6c8" opacity="0.25"/><circle cx="200" cy="200" r="120" fill="#ffeb99" opacity="0.4"/>
  <path d="M200 40 L232 168 L360 200 L232 232 L200 360 L168 232 L40 200 L168 168 Z" fill="#fff3b0"/>
  <circle cx="200" cy="200" r="46" fill="#ffffff"/>
</svg>
""")
put("diya-flame", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="300" height="300">
  <!-- The Nachiketa fire: a small sacred fire in a square fire-altar. -->
  <rect x="40" y="200" width="220" height="70" fill="#a8703a" stroke="#7a4a22" stroke-width="6"/>
  <path d="M150 40 Q210 120 190 190 L110 190 Q90 120 150 40 Z" fill="#ff8c3a"/>
  <path d="M150 90 Q185 140 172 190 L128 190 Q115 140 150 90 Z" fill="#ffd447"/>
</svg>
""")


def grad(i, a, b):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{a}"/><stop offset="100%" stop-color="{b}"/></linearGradient>'


def bg(name, comment, defs, body):
    (B / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">\n  <!-- {comment} -->\n  <defs>{defs}</defs>\n{body}\n</svg>\n')


def wheel(cx, cy, r, col="#7a4a2a"):
    spokes = "".join(f'<path d="M{cx} {cy} L{cx + r * __import__("math").cos(k * 0.3927):.0f} {cy + r * __import__("math").sin(k * 0.3927):.0f}" stroke="{col}" stroke-width="{max(3, r // 18)}"/>' for k in range(16))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{max(6, r // 7)}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.82:.0f}" fill="none" stroke="{col}" stroke-width="{max(2, r // 25)}"/>{spokes}'
            f'<circle cx="{cx}" cy="{cy}" r="{max(8, r // 6)}" fill="{col}"/>')


# Konark: the stone chariot temple with giant wheels and horses, at sunrise.
bg("konark", "Konark Sun Temple, Odisha (illustrated): the stone chariot of the Sun with carved wheels and horses, at sunrise.",
   grad("kn-sky", "#ffb86b", "#ffe9c4") + grad("kn-stone", "#c98a5a", "#9a6038"),
   f"""  <rect width="1920" height="1080" fill="url(#kn-sky)"/>
  <circle cx="1560" cy="300" r="120" fill="#fff0a0" opacity="0.9"/>
  <path d="M560 760 L620 420 L760 380 L960 200 L1160 380 L1300 420 L1360 760 Z" fill="url(#kn-stone)"/>
  {"".join(f'<rect x="{600 + i * 10}" y="{460 + i * 70}" width="{720 - i * 20}" height="20" fill="#8a5030" opacity="0.6"/>' for i in range(4))}
  <path d="M900 260 L960 200 L1020 260 Z" fill="#7a4a2a"/>
  <rect x="520" y="740" width="880" height="80" fill="#a86a40"/>
  {wheel(640, 820, 90)}{wheel(860, 820, 90)}{wheel(1080, 820, 90)}{wheel(1300, 820, 90)}
  <g fill="#9a6038">{"".join(f'<path d="M{300 + k * 70} 860 l20 -110 l50 -20 l30 30 l-20 20 l-20 -10 l-10 90 Z"/>' for k in range(3))}</g>
  <rect y="910" width="1920" height="170" fill="#e8d4a8"/>""")
# Lanka battlefield camp at night (the Vanara camp): tents, torches, moon.
bg("lanka-camp", "The Vanara army camp near Lanka at night: tents, torches, a big moon, the sea behind.",
   grad("lc-sky", "#1b2350", "#3a3f78"),
   f"""  <rect width="1920" height="1080" fill="url(#lc-sky)"/>
  <circle cx="1500" cy="240" r="90" fill="#fff6d8"/>
  <g fill="#fff">{"".join(f'<circle cx="{(k * 397 + k * k * 53) % 1920}" cy="{(k * 211 + k * k * 29) % 420}" r="3"/>' for k in range(40))}</g>
  <rect y="600" width="1920" height="120" fill="#24406a"/>
  <path d="M0 700 Q960 660 1920 700 L1920 1080 L0 1080 Z" fill="#6a5a3a"/>
  {"".join(f'<path d="M{x} 800 L{x + 110} 640 L{x + 220} 800 Z" fill="#c8a060"/><path d="M{x + 110} 640 L{x + 110} 800" stroke="#7a5a2a" stroke-width="5"/>' for x in (120, 1500))}
  {"".join(f'<rect x="{x}" y="700" width="10" height="120" fill="#5a3a20"/><path d="M{x + 5} 660 q20 30 0 45 q-20 -15 0 -45" fill="#ffb02e"/>' for x in (420, 1380))}""")
# Himalaya at night with glowing herbs (where Hanuman searched).
bg("herb-mountains", "The Himalayas at night: snowy peaks under stars, slopes covered in softly glowing healing herbs.",
   grad("hm-sky", "#16204a", "#41507f"),
   f"""  <rect width="1920" height="1080" fill="url(#hm-sky)"/>
  <g fill="#fff">{"".join(f'<circle cx="{(k * 331 + k * k * 53) % 1920}" cy="{(k * 173 + k * k * 29) % 380}" r="{2 + k % 2}"/>' for k in range(50))}</g>
  <path d="M0 700 L380 300 L640 560 L960 220 L1300 600 L1560 360 L1920 700 Z" fill="#5e6f9a"/>
  <path d="M320 360 L380 300 L440 370 Z M900 290 L960 220 L1030 300 Z M1500 420 L1560 360 L1620 430 Z" fill="#f4f8ff"/>
  <path d="M0 760 Q960 640 1920 760 L1920 1080 L0 1080 Z" fill="#2f5a3a"/>
  {"".join(f'<circle cx="{(k * 293) % 1920}" cy="{780 + (k * 97) % 260}" r="9" fill="#c8ff7a"/><circle cx="{(k * 293) % 1920}" cy="{780 + (k * 97) % 260}" r="22" fill="#eaffb0" opacity="0.25"/>' for k in range(26))}""")
# Dronagiri village, Uttarakhand (real place).
HOUSE = '<g transform="translate({x} {y})"><rect x="0" y="0" width="160" height="110" fill="#b8a080" stroke="#7a6040" stroke-width="5"/><path d="M-20 0 L80 -70 L180 0 Z" fill="#6a7a8a"/><rect x="60" y="45" width="40" height="65" fill="#6a4a2a"/></g>'
HOUSES = "".join(HOUSE.format(x=x, y=y) for x, y in ((220, 740), (520, 700), (1380, 720), (1660, 760)))
bg("dronagiri-village", "Dronagiri village, Chamoli, Uttarakhand (illustrated): stone-and-wood houses, terraced fields, the Dunagiri peak behind.",
   grad("dv-sky", "#8fc8f0", "#f4f8ff"),
   f"""  <rect width="1920" height="1080" fill="url(#dv-sky)"/>
  <path d="M600 620 L1100 160 L1600 620 Z" fill="#b8c4d8"/><path d="M1000 250 L1100 160 L1200 260 L1150 240 L1100 280 L1040 240 Z" fill="#fff"/>
  <path d="M0 640 Q500 560 960 620 Q1400 680 1920 600 L1920 1080 L0 1080 Z" fill="#7fae5a"/>
  {"".join(f'<path d="M0 {700 + i * 70} Q960 {660 + i * 70} 1920 {700 + i * 70}" stroke="#5f8e3a" stroke-width="6" fill="none"/>' for i in range(5))}
  {HOUSES}""")
# Yama's palace gate: deep blue, quiet, not scary.
bg("yama-door", "The door of Yama's home: a calm, deep-blue palace gate with lamps, under a starry sky. Quiet, not scary.",
   grad("yd-sky", "#1c1f4a", "#3b3270"),
   f"""  <rect width="1920" height="1080" fill="url(#yd-sky)"/>
  <g fill="#fff">{"".join(f'<circle cx="{(k * 277 + k * k * 53) % 1920}" cy="{(k * 151 + k * k * 29) % 360}" r="2.5"/>' for k in range(45))}</g>
  <rect x="560" y="300" width="800" height="600" fill="#2a3a6a" stroke="#c8a85a" stroke-width="8"/>
  <path d="M520 300 L960 140 L1400 300 Z" fill="#33487e" stroke="#c8a85a" stroke-width="8"/>
  <rect x="800" y="520" width="320" height="380" rx="160" fill="#141a38" stroke="#c8a85a" stroke-width="8"/>
  {"".join(f'<rect x="{x}" y="560" width="26" height="80" fill="#c8a85a"/><circle cx="{x + 13}" cy="545" r="20" fill="#ffd77a"/>' for x in (690, 1204))}
  <rect y="900" width="1920" height="180" fill="#2a2850"/>
  {"".join(f'<rect x="{700 - i * 40}" y="{900 + i * 30}" width="{520 + i * 80}" height="30" fill="#3a3a68" stroke="#26264a" stroke-width="3"/>' for i in range(3))}""")
# Nachiketa Tal (real place): a quiet forest lake near Uttarkashi with a small temple.
bg("nachiketa-tal", "Nachiketa Tal, near Uttarkashi, Uttarakhand (illustrated): a calm green lake ringed by deodar and oak forest, a small temple on the bank.",
   grad("nt-sky", "#9ad0f0", "#eef8ff") + grad("nt-water", "#4a9a8a", "#2a6a6a"),
   f"""  <rect width="1920" height="1080" fill="url(#nt-sky)"/>
  <path d="M0 520 L300 300 L620 480 L980 260 L1340 460 L1660 280 L1920 460 L1920 620 L0 620 Z" fill="#7a9ab8"/>
  {"".join(f'<path d="M{x} 640 L{x + 40} 500 L{x + 80} 640 Z" fill="#2f6a3a"/>' for x in range(0, 1920, 70))}
  <ellipse cx="960" cy="800" rx="820" ry="170" fill="url(#nt-water)"/>
  <g stroke="#fff" stroke-width="5" opacity="0.45"><path d="M600 790 L720 790"/><path d="M1100 830 L1240 830"/><path d="M880 760 L960 760"/></g>
  <g transform="translate(1520 560)"><rect x="0" y="0" width="140" height="110" fill="#f5efe2" stroke="#c9b08a" stroke-width="5"/><path d="M-10 0 L70 -90 L150 0 Z" fill="#d8823a"/><path d="M70 -90 L70 -130" stroke="#8a5a2a" stroke-width="5"/><path d="M70 -130 L104 -120 L70 -110 Z" fill="#f08a24"/></g>
  <path d="M0 920 Q960 980 1920 920 L1920 1080 L0 1080 Z" fill="#5f8e4a"/>""")
# Vajashravas' ashram with the fire ritual.
bg("ashram-yajna", "A forest ashram: thatched huts, a smoking fire-altar, cows grazing, morning light.",
   grad("ay-sky", "#bfe3f5", "#fff6e0"),
   f"""  <rect width="1920" height="1080" fill="url(#ay-sky)"/>
  {"".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#4f9a50"/>' for x, y, r in ((120, 560, 180), (420, 520, 150), (1560, 540, 170), (1820, 580, 160)))}
  <path d="M0 640 Q960 600 1920 640 L1920 1080 L0 1080 Z" fill="#9cc46a"/>
  {"".join(f'<g transform="translate({x} 560)"><rect x="0" y="40" width="220" height="140" fill="#d8b888"/><path d="M-30 50 L110 -60 L250 50 Z" fill="#b8903a"/><rect x="80" y="100" width="60" height="80" fill="#7a4a2a"/></g>' for x in (260, 1380))}
  <rect x="860" y="760" width="200" height="60" fill="#a8703a"/><path d="M960 620 Q1000 700 990 760 L930 760 Q920 700 960 620 Z" fill="#ff8c3a"/>
  <path d="M960 600 Q900 520 980 440 Q1040 380 980 300" stroke="#d0d0d0" stroke-width="22" fill="none" opacity="0.5" stroke-linecap="round"/>""")
# Erumeli: the Vavar mosque and the Dharma Sastha temple, pilgrims in black.
bg("erumeli", "Erumeli, Kerala (illustrated): the Vavar mosque with green dome and the Sastha temple across the road, coconut palms.",
   grad("er-sky", "#8fd0f5", "#fff4dc"),
   f"""  <rect width="1920" height="1080" fill="url(#er-sky)"/>
  {"".join(f'<path d="M{x} 760 Q{x + 20} 560 {x - 10} 380" stroke="#8a6a3a" stroke-width="18" fill="none"/>' + "".join(f'<path d="M{x - 10} 380 q{dx} {dy} {dx * 2} {dy * 0.6:.0f}" stroke="#3f8a45" stroke-width="16" fill="none" stroke-linecap="round"/>' for dx, dy in ((-60, 20), (60, 20), (-40, -30), (40, -30), (0, 50))) for x in (120, 1820, 960))}
  <g transform="translate(300 480)"><rect x="0" y="100" width="420" height="220" fill="#f5f5f0" stroke="#c8c8b8" stroke-width="5"/><path d="M110 100 Q210 -40 310 100 Z" fill="#2e8b57"/><path d="M210 -10 L210 -50" stroke="#c8a85a" stroke-width="6"/><circle cx="210" cy="-58" r="10" fill="#c8a85a"/>
    <rect x="-30" y="20" width="40" height="300" fill="#f5f5f0" stroke="#c8c8b8" stroke-width="4"/><path d="M-36 20 Q-10 -30 16 20 Z" fill="#2e8b57"/>
    <rect x="410" y="20" width="40" height="300" fill="#f5f5f0" stroke="#c8c8b8" stroke-width="4"/><path d="M404 20 Q430 -30 456 20 Z" fill="#2e8b57"/>
    <rect x="160" y="200" width="100" height="120" rx="50" fill="#6a8a7a"/></g>
  <g transform="translate(1180 500)"><rect x="0" y="60" width="380" height="240" fill="#f5efe2" stroke="#d8ccb4" stroke-width="5"/><path d="M-40 70 L190 -50 L420 70 Z" fill="#b8503a"/><rect x="140" y="160" width="100" height="140" fill="#7a4a2a"/></g>
  <rect y="800" width="1920" height="280" fill="#c8b890"/>""")
# Ponnambalamedu at night: dark hills, the Sabarimala shrine glowing, a bright star above.
bg("makaravilakku-night", "Sabarimala hills on Makara Sankranti evening: dark forested hills, the shrine's lamps glowing, a bright star in the sky.",
   grad("mv-sky", "#101a40", "#3a2f6a"),
   f"""  <rect width="1920" height="1080" fill="url(#mv-sky)"/>
  <g fill="#fff">{"".join(f'<circle cx="{(k * 313 + k * k * 53) % 1920}" cy="{(k * 139 + k * k * 29) % 420}" r="2.5"/>' for k in range(50))}</g>
  <path d="M0 640 Q300 420 700 560 Q1000 380 1300 540 Q1600 420 1920 600 L1920 1080 L0 1080 Z" fill="#1f3a2a"/>
  <path d="M0 780 Q500 660 960 720 Q1400 780 1920 700 L1920 1080 L0 1080 Z" fill="#16301f"/>
  <circle cx="1340" cy="500" r="16" fill="#ffd77a"/><circle cx="1340" cy="500" r="50" fill="#ffd77a" opacity="0.25"/>
  <g transform="translate(560 640)"><rect x="0" y="40" width="200" height="90" fill="#c8a060"/><path d="M-20 50 L100 -20 L220 50 Z" fill="#d8b040"/>{"".join(f'<circle cx="{20 + k * 32}" cy="150" r="7" fill="#ffd77a"/>' for k in range(6))}</g>""")

if __name__ == "__main__":
    print("art written")
