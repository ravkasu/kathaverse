"""Art for Episodes 31-32. Run from channels/kathaverse.
Ep 31 Bhishma's promise and the bed of arrows (Bhishma Kund, Narkatari, Kurukshetra, Haryana)
Ep 32 Hanuman's tail and proud Bhima (Hanuman Chatti, on the way to Badrinath, Uttarakhand)
Human characters are respectful recolours of existing art; props and backgrounds are new flat SVGs."""
import re
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    return s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)


def put(folder, name, svg):
    (folder / f"{name}.svg").write_text(svg)


# ---------------------------------------------------------------- Ep 31
# Grandfather Bhishma: the king's figure with silver hair, a long white beard and a white-and-silver look.
BEARD = """  <!-- long white beard -->
  <path d="M228 186 Q232 262 262 306 Q286 344 300 352 Q314 344 338 306 Q368 262 372 186 Q356 204 330 208 Q300 200 270 208 Q244 204 228 186 Z" fill="#f4f4f2"/>
  <g stroke="#d4d4d0" stroke-width="4" fill="none" stroke-linecap="round"><path d="M270 244 Q280 290 296 326"/><path d="M330 244 Q320 290 304 326"/><path d="M300 240 L300 330"/></g>
  <!-- royal moustache -->"""
bh = recolour("king", {"#fbf6ea": "#f7f8fb", "#1d1410": "#f4f4f2"},
              "Grandfather Bhishma, son of Ganga: tall old warrior, silver hair, long white beard, white clothes with gold borders. Drawn with respect.")
bh = bh.replace("  <!-- royal moustache -->", BEARD, 1)
bh = re.sub(r'(<g id="eyes-closed">.*?</g>)', lambda m: m[1].replace("#f4f4f2", "#1d1410"), bh, flags=re.S)
bh = bh.replace('fill="#f4f4f2"/>\n  <g id="mouth-open">', 'fill="#e4e4e0"/>\n  <g id="mouth-open">')
put(C, "bhishma", bh)

# Bhishma lying on his bed of arrows: calm, awake, no wounds. The arrows stand in the ground like a cot under him.
inner = bh[bh.find("<defs>"):bh.rfind("</svg>")]
inner = re.sub(r'  <ellipse cx="300" cy="868".*?/>\n', "", inner)
ids = "".join(f'<path d="M{x} 588 L{x} 392"/>' for x in range(190, 900, 34))
heads = "".join(f'<path d="M{x - 8} 398 L{x} 372 L{x + 8} 398 Z"/>' for x in range(190, 900, 34))
feathers = "".join(f'<path d="M{x} 548 L{x - 10} 572 L{x - 10} 588 L{x} 570 L{x + 10} 588 L{x + 10} 572 Z"/>' for x in range(190, 900, 34))
pillow = "".join(f'<path d="M{a} 588 L{b} 352"/>' for a, b in ((60, 92), (100, 112), (140, 132)))
put(C, "bhishma-resting", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 620" width="960" height="620">
  <!-- Bhishma resting on the bed of arrows, calm and awake, with three arrows as his pillow. Gentle, no wounds. Drawn with respect. -->
  <ellipse cx="490" cy="590" rx="450" ry="24" fill="#000" opacity="0.18"/>
  <g stroke="#8a5a2a" stroke-width="7">{ids}{pillow}</g>
  <g fill="#c8ccd2" stroke="#8a9098" stroke-width="2">{heads}</g>
  <g fill="#d7263d">{feathers}</g>
  <g transform="translate(20 562) rotate(-90)">
  {inner}</g>
</svg>
""")

# Young Devavrata (Bhishma as a prince): Arjuna's figure without the crown jewels' blue, in purple armour.
put(C, "devavrata", recolour("arjuna", {"#2f6f8f": "#6a3f9a", "#4a93b5": "#9366c4", "#c62f3a": "#6a3f9a",
                                          "#e9b582": "#c08a5a", "#d59a62": "#b57a4c"},
    "Prince Devavrata, who became Bhishma: young prince in purple armour with a bow. Drawn with respect."))
put(C, "shantanu", recolour("king", {"#fbf6ea": "#c9486a", "#1d1410": "#4a4038"},
    "King Shantanu of Hastinapura, Devavrata's father: kind king in a rose robe. Drawn with respect."))
put(C, "yudhishthira", recolour("king", {"#fbf6ea": "#3f7f8f"},
    "Yudhishthira, the eldest Pandava: calm king in a teal robe. Drawn with respect."))
put(C, "fisher-chief", recolour("nanda", {"#f2c94c": "#3f9a94", "#c99a1e": "#2a6f6a", "#d7263d": "#e0a040", "#d79a1e": "#2a6f6a"},
    "The chief of the fishermen, Satyavati's father: turban, teal kurta and a boat pole. Drawn with respect."))
put(C, "satyavati", recolour("savitri", {"#d9473a": "#3f8fc4", "#2e6b3f": "#e07a3a"},
    "Satyavati, the fisher chief's daughter: blue sari with an orange blouse. Drawn with respect."))

# The spring that rose when Arjuna's arrow opened the earth.
put(C, "arrow-spring", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 600" width="400" height="600">
  <!-- A clear spring of water rising from the ground where an arrow opened the earth. -->
  <defs><linearGradient id="as-w" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#dff5ff"/><stop offset="100%" stop-color="#4fb0e4"/></linearGradient></defs>
  <ellipse cx="200" cy="566" rx="180" ry="28" fill="#4fb0e4"/><ellipse cx="200" cy="562" rx="130" ry="17" fill="#a6defa"/>
  <path d="M176 566 Q170 300 188 120 Q200 70 212 120 Q230 300 224 566 Z" fill="url(#as-w)"/>
  <g stroke="#8fd4f6" stroke-width="16" fill="none" stroke-linecap="round">
    <path d="M196 130 Q150 50 90 130 Q70 170 64 230"/><path d="M204 130 Q250 50 310 130 Q330 170 336 230"/>
    <path d="M194 180 Q160 130 124 190 Q112 220 108 270"/><path d="M206 180 Q240 130 276 190 Q288 220 292 270"/></g>
  <g fill="#c8ecff"><circle cx="60" cy="270" r="10"/><circle cx="340" cy="270" r="10"/><circle cx="106" cy="310" r="9"/><circle cx="294" cy="310" r="9"/><circle cx="200" cy="50" r="10"/><circle cx="160" cy="66" r="7"/><circle cx="242" cy="66" r="7"/></g>
</svg>
""")

put(B, "hastinapura-court", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- The royal court of Hastinapura (illustrated): sandstone arches, hanging lamps, a gold throne at the back. -->
  <defs><linearGradient id="hc-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#e8b27a"/><stop offset="100%" stop-color="#f6d9ae"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#hc-wall)"/>
  <g fill="#9cd0ee"><path d="M180 760 L180 420 Q330 250 480 420 L480 760 Z"/><path d="M1440 760 L1440 420 Q1590 250 1740 420 L1740 760 Z"/></g>
  <g fill="#7fae6a"><path d="M180 690 Q330 640 480 690 L480 760 L180 760 Z"/><path d="M1440 690 Q1590 640 1740 690 L1740 760 L1440 760 Z"/></g>
  <g fill="none" stroke="#b8743a" stroke-width="16"><path d="M180 760 L180 420 Q330 250 480 420 L480 760"/><path d="M1440 760 L1440 420 Q1590 250 1740 420 L1740 760"/></g>
  <path d="M700 760 L700 380 Q960 150 1220 380 L1220 760 Z" fill="#a8324a"/>
  <path d="M700 760 L700 380 Q960 150 1220 380 L1220 760" fill="none" stroke="#e0b040" stroke-width="16"/>
  <g transform="translate(960 760)"><rect x="-110" y="-110" width="220" height="110" fill="#e0b040"/><path d="M-120 -110 L-120 -300 Q0 -400 120 -300 L120 -110 Z" fill="#ffd447" stroke="#c8960a" stroke-width="8"/>
    <path d="M-76 -110 L-76 -270 Q0 -330 76 -270 L76 -110 Z" fill="#c9486a"/></g>
  <g fill="#c98a50"><rect x="560" y="0" width="70" height="760"/><rect x="1290" y="0" width="70" height="760"/><rect x="0" y="0" width="70" height="760"/><rect x="1850" y="0" width="70" height="760"/></g>
  <g fill="#e0b040"><rect x="545" y="60" width="100" height="26"/><rect x="1275" y="60" width="100" height="26"/><rect x="545" y="720" width="100" height="40"/><rect x="1275" y="720" width="100" height="40"/></g>
  <rect width="1920" height="60" fill="#a8623a"/>
  <g stroke="#8a5a2a" stroke-width="5"><path d="M330 60 L330 170"/><path d="M1590 60 L1590 170"/></g>
  <g fill="#ffd447"><path d="M290 170 L370 170 L350 200 L310 200 Z"/><path d="M1550 170 L1630 170 L1610 200 L1570 200 Z"/></g>
  <g fill="#ff9a3a"><path d="M330 130 Q346 154 330 170 Q314 154 330 130 Z"/><path d="M1590 130 Q1606 154 1590 170 Q1574 154 1590 130 Z"/></g>
  <rect y="760" width="1920" height="320" fill="#d89a62"/>
  <path d="M620 1080 L800 760 L1120 760 L1300 1080 Z" fill="#a8324a"/><path d="M660 1080 L820 760 M1260 1080 L1100 760" stroke="#e0b040" stroke-width="10"/>
</svg>
""")

put(B, "bhishma-kund", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Bhishma Kund, Narkatari, Kurukshetra, Haryana (illustrated): a stepped water tank beside a small white temple, green fields around. -->
  <defs><linearGradient id="bk-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#86c6ec"/><stop offset="100%" stop-color="#fdf0d2"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#bk-sky)"/>
  <g fill="#fff" opacity="0.8"><ellipse cx="380" cy="190" rx="130" ry="34"/><ellipse cx="1500" cy="150" rx="150" ry="36"/></g>
  <path d="M0 600 Q480 560 960 596 Q1440 560 1920 600 L1920 800 L0 800 Z" fill="#8fbf5a"/>
  <g fill="#4f8a3a"><circle cx="120" cy="540" r="100"/><circle cx="260" cy="570" r="74"/><circle cx="1800" cy="540" r="110"/><circle cx="1650" cy="574" r="70"/></g>
  <g transform="translate(1180 330)">
    <rect x="-200" y="130" width="400" height="190" fill="#fbf7ee" stroke="#c8a878" stroke-width="6"/>
    <g fill="#e88a3a"><path d="M-160 320 L-160 220 Q-120 170 -80 220 L-80 320 Z"/><path d="M80 320 L80 220 Q120 170 160 220 L160 320 Z"/></g>
    <path d="M-46 320 L-46 210 Q0 150 46 210 L46 320 Z" fill="#7a4a28"/>
    <rect x="-220" y="108" width="440" height="26" fill="#f0dcb8" stroke="#c8a878" stroke-width="5"/>
    <path d="M-96 108 Q-90 -40 0 -140 Q90 -40 96 108 Z" fill="#fbf7ee" stroke="#c8a878" stroke-width="6"/>
    <g stroke="#c8a878" stroke-width="4" fill="none"><path d="M-40 104 Q-36 -30 0 -130"/><path d="M40 104 Q36 -30 0 -130"/></g>
    <circle cx="0" cy="-146" r="12" fill="#e0b040"/><path d="M0 -156 L0 -230" stroke="#8a5a2a" stroke-width="5"/><path d="M0 -230 L58 -212 L0 -194 Z" fill="#f08a24"/>
  </g>
  <rect y="650" width="1920" height="430" fill="#dcc49a"/>
  <path d="M420 700 L1640 700 L1760 900 L300 900 Z" fill="#c86a4a"/>
  <path d="M460 724 L1600 724 L1700 884 L360 884 Z" fill="#dc8a66"/>
  <path d="M500 748 L1560 748 L1640 868 L420 868 Z" fill="#c86a4a"/>
  <path d="M540 772 L1520 772 L1580 852 L480 852 Z" fill="#3f9ac4"/>
  <g stroke="#a6defa" stroke-width="5" stroke-linecap="round"><path d="M640 800 L740 800"/><path d="M900 826 L1020 826"/><path d="M1240 798 L1340 798"/></g>
  <path d="M0 940 Q960 920 1920 940 L1920 1080 L0 1080 Z" fill="#cbb080"/>
</svg>
""")

# ---------------------------------------------------------------- Ep 32
# Bhima: the big demon-king figure as a friendly strongman. Warm skin, no horns, red and green clothes, his famous mace.
bm = recolour("hiranyakashipu", {"#c0544a": "#d9a06a", "#9e3a34": "#c08450", "#b04a40": "#c98e5a", "#7a2a24": "#9a6236",
                                 "#5a1a14": "#7a4520", "#2b2b6e": "#c0392b", "#2a1a3a": "#1d1410", "hk-": "bm-"},
              "Bhima, the strongest Pandava: big, brave and a little proud, gold crown and mace. Friendly for kids. Drawn with respect.")
bm = re.sub(r"  <!-- horns -->\n.*?\n.*?\n", "", bm, count=1)
bm = bm.replace("M240 200 L285 214", "M240 208 Q262 194 285 204").replace("M360 200 L315 214", "M360 208 Q338 194 315 204")
bm = bm.replace('stroke-width="12" stroke-linecap="round"/>', 'stroke-width="11" stroke-linecap="round" fill="none"/>')
bm = re.sub(r'<g id="mouth-open">.*?</g>', '<g id="mouth-open"><path d="M276 308 Q300 338 324 308 Q300 314 276 308 Z" fill="#6b1f1f"/></g>', bm, flags=re.S)
put(C, "bhima", bm)

put(C, "draupadi", recolour("savitri", {"#d9473a": "#c23a8a", "#2e6b3f": "#e0a020"},
    "Draupadi: magenta sari with a golden blouse, flowers in her hair. Drawn with respect."))

# Hanuman disguised as a sleepy old monkey: lying across the path, greying fur, a very long tail. His head is Hanuman's, without the crown.
hn = (C / "hanuman.svg").read_text()
head = hn[hn.find("  <!-- head -->"):hn.rfind("</svg>")]
head = re.sub(r"  <!-- crown -->\n.*?\n.*?\n.*?\n", "", head, count=1)
put(C, "old-monkey", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 460" width="1200" height="460">
  <!-- Hanuman as a sleepy old monkey lying across the path: grey-brown fur, white brows, a long, long tail. Drawn with respect. -->
  <defs>
    <linearGradient id="hn-fur" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#c4a484"/><stop offset="100%" stop-color="#9c7c5e"/></linearGradient>
    <linearGradient id="hn-gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ffe27a"/><stop offset="100%" stop-color="#d79a1e"/></linearGradient>
  </defs>
  <ellipse cx="600" cy="430" rx="580" ry="24" fill="#000" opacity="0.16"/>
  <path d="M640 380 Q800 330 900 388 Q1010 440 1100 390 Q1168 346 1130 300 Q1096 272 1078 312" stroke="url(#hn-fur)" stroke-width="40" fill="none" stroke-linecap="round"/>
  <path d="M640 380 Q800 330 900 388 Q1010 440 1100 390" stroke="#8a6a4c" stroke-width="4" stroke-dasharray="4 22" fill="none"/>
  <path d="M250 300 Q400 200 580 262 Q700 310 690 420 L240 424 Q210 350 250 300 Z" fill="url(#hn-fur)"/>
  <path d="M470 424 Q460 300 580 296 Q690 310 690 424 Z" fill="#d7263d"/>
  <path d="M470 418 Q462 304 560 296" stroke="url(#hn-gold)" stroke-width="9" fill="none"/>
  <path d="M600 414 Q680 380 730 414" stroke="url(#hn-fur)" stroke-width="42" stroke-linecap="round" fill="none"/>
  <ellipse cx="748" cy="416" rx="36" ry="18" fill="#e6caa8"/>
  <path d="M330 330 Q300 400 190 412" stroke="url(#hn-fur)" stroke-width="44" stroke-linecap="round" fill="none"/>
  <circle cx="178" cy="412" r="24" fill="#e6caa8"/>
  <g transform="translate(-40 70)">
{head.replace("#f2c08a", "#e6caa8").replace("#f7d3a6", "#f2dfc6").replace('stroke="#8a4a1a" stroke-width="6"', 'stroke="#ffffff" stroke-width="11"')}  </g>
</svg>
""")

put(C, "saugandhika", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- The Saugandhika flower: a glowing golden lotus with a wonderful smell. -->
  <defs><radialGradient id="sg-glow"><stop offset="0%" stop-color="#fff3b0" stop-opacity="0.9"/><stop offset="100%" stop-color="#ffd447" stop-opacity="0"/></radialGradient>
    <linearGradient id="sg-p" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#fff0a0"/><stop offset="100%" stop-color="#f0a020"/></linearGradient></defs>
  <circle cx="200" cy="200" r="195" fill="url(#sg-glow)"/>
  <path d="M200 290 Q204 350 190 390" stroke="#4f8a3a" stroke-width="14" fill="none"/>
  <g fill="url(#sg-p)" stroke="#d08a10" stroke-width="4">
    <path d="M200 290 Q60 280 40 190 Q130 180 200 290 Z"/><path d="M200 290 Q340 280 360 190 Q270 180 200 290 Z"/>
    <path d="M200 290 Q90 220 100 110 Q190 160 200 290 Z"/><path d="M200 290 Q310 220 300 110 Q210 160 200 290 Z"/>
    <path d="M200 290 Q130 180 200 70 Q270 180 200 290 Z"/></g>
  <circle cx="200" cy="262" r="20" fill="#ffe27a" stroke="#d08a10" stroke-width="4"/>
</svg>
""")


def plantain(x, y, k, flip=1):
    return (f'<g transform="translate({x} {y}) scale({k * flip} {k})"><path d="M-22 0 Q-14 -180 -8 -300 L10 -300 Q18 -180 24 0 Z" fill="#a8b45a" stroke="#7a8a3a" stroke-width="4"/>'
            '<g fill="#4fa04a" stroke="#2f7a34" stroke-width="4"><path d="M0 -300 Q-110 -420 -230 -300 Q-120 -330 0 -290 Z"/><path d="M0 -300 Q110 -420 230 -300 Q120 -330 0 -290 Z"/>'
            '<path d="M0 -300 Q-130 -300 -190 -170 Q-90 -250 0 -285 Z"/><path d="M0 -300 Q130 -300 190 -170 Q90 -250 0 -285 Z"/><path d="M0 -296 Q-50 -440 -10 -500 Q50 -430 6 -296 Z"/></g>'
            '<g fill="#ffd447" stroke="#c8960a" stroke-width="3"><path d="M16 -270 Q50 -260 46 -220 Q30 -240 14 -246 Z"/><path d="M14 -246 Q48 -232 42 -194 Q26 -216 12 -222 Z"/></g></g>')


put(B, "plantain-grove", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- The plantain grove at the foot of the Himalayan mountains, where Bhima met Hanuman: snow peaks, banana plants, a forest path. -->
  <defs><linearGradient id="pg-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8accee"/><stop offset="100%" stop-color="#f0fae4"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#pg-sky)"/>
  <path d="M0 620 L330 260 L560 480 L900 170 L1240 500 L1500 280 L1920 620 Z" fill="#9fb4d4"/>
  <g fill="#fff"><path d="M330 260 L250 348 L300 336 L336 362 L372 330 L412 340 Z"/><path d="M900 170 L804 258 L860 250 L902 286 L944 250 L992 262 Z"/><path d="M1500 280 L1426 344 L1476 340 L1506 366 L1540 336 L1580 344 Z"/></g>
  <path d="M0 600 Q480 520 960 580 Q1440 520 1920 600 L1920 820 L0 820 Z" fill="#6aa65a"/>
  {plantain(520, 720, 0.62)}{plantain(1400, 720, 0.62, -1)}{plantain(760, 690, 0.46)}{plantain(1170, 690, 0.46, -1)}
  <path d="M0 720 Q960 680 1920 720 L1920 1080 L0 1080 Z" fill="#7fbf5a"/>
  <path d="M900 700 Q1000 700 1040 706 Q1160 860 1420 1080 L520 1080 Q820 860 900 700 Z" fill="#dcc08a"/>
  {plantain(150, 860, 1.15)}{plantain(1770, 860, 1.15, -1)}
</svg>
""")

put(B, "hanuman-chatti", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Hanuman Chatti, on the road to Badrinath, Uttarakhand (illustrated): a small saffron temple by the mountain road, steep hills and snow peaks. -->
  <defs><linearGradient id="hch-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#6fb8ea"/><stop offset="100%" stop-color="#e8f6ff"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#hch-sky)"/>
  <path d="M560 560 L960 130 L1340 560 Z" fill="#b8c6de"/><path d="M960 130 L852 246 L912 236 L958 276 L1010 232 L1062 246 Z" fill="#fff"/>
  <path d="M0 260 Q300 320 520 560 L760 760 L0 760 Z" fill="#6a9460"/><path d="M1920 220 Q1640 300 1420 540 L1180 760 L1920 760 Z" fill="#5a8452"/>
  <g fill="#3f6a44"><path d="M120 560 L160 440 L200 560 Z"/><path d="M230 620 L270 500 L310 620 Z"/><path d="M360 670 L396 560 L432 670 Z"/><path d="M1760 540 L1800 420 L1840 540 Z"/><path d="M1650 610 L1690 490 L1730 610 Z"/><path d="M1530 670 L1566 560 L1602 670 Z"/></g>
  <path d="M0 740 Q960 690 1920 740 L1920 1080 L0 1080 Z" fill="#8ab068"/>
  <g transform="translate(1060 460)">
    <rect x="-190" y="110" width="380" height="200" fill="#f08a3a" stroke="#b8541a" stroke-width="6"/>
    <path d="M-50 310 L-50 190 Q0 130 50 190 L50 310 Z" fill="#6a2a1a"/>
    <g fill="#ffd9a0"><rect x="-150" y="180" width="60" height="70" rx="28"/><rect x="90" y="180" width="60" height="70" rx="28"/></g>
    <path d="M-220 110 L220 110 L196 78 L-196 78 Z" fill="#d7263d"/>
    <path d="M-90 78 Q-84 -40 0 -120 Q84 -40 90 78 Z" fill="#f6a04a" stroke="#b8541a" stroke-width="6"/>
    <g stroke="#b8541a" stroke-width="4"><path d="M-82 34 L82 34"/><path d="M-66 -14 L66 -14"/><path d="M-42 -62 L42 -62"/></g>
    <circle cx="0" cy="-128" r="12" fill="#e0b040"/><path d="M0 -138 L0 -220" stroke="#8a5a2a" stroke-width="5"/><path d="M0 -220 L66 -200 L0 -180 Z" fill="#d7263d"/>
    <path d="M-190 92 Q0 130 190 92" stroke="#ffc93c" stroke-width="8" stroke-dasharray="6 10" fill="none"/>
  </g>
  <path d="M0 840 Q960 790 1920 840 L1920 960 Q960 900 0 960 Z" fill="#8a8f98"/><path d="M0 900 Q960 846 1920 900" stroke="#fff" stroke-width="6" stroke-dasharray="50 40" fill="none"/>
  <path d="M0 960 Q960 900 1920 960 L1920 1080 L0 1080 Z" fill="#7aa258"/>
</svg>
""")

if __name__ == "__main__":
    print("art for 31-32 written")
