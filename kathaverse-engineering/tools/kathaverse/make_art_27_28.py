"""Art for Episodes 27-28. Run from channels/kathaverse.
Ep 27 Kannappa, the hunter who gave his heart (Srikalahasti temple, Tirupati district, Andhra Pradesh)
Ep 28 Ganesha and Kubera's feast (Kuber Bhandari temple, Karnali, Vadodara district, Gujarat)
Human characters are respectful recolours of existing art; animals, props and backgrounds are new flat SVGs."""
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    return s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)


def put(folder, name, svg):
    (folder / f"{name}.svg").write_text(svg)


# ---------------------------------------------------------------- Ep 27
# Thinnan / Kannappa: a young hunter chief's son. Ekalavya's figure with a red-brown hunter's cloth and a red sash.
put(C, "kannappa", recolour("ekalavya", {"#9a6038": "#7a3a22", "#d7263d": "#e0453a"},
    "Thinnan (Kannappa): a young hunter of the forest, red-brown hunter's cloth, bow and quiver, a peacock feather in his hair. Drawn with respect."))

# Shivagochariyar: the temple priest. Sudama's figure in a saffron dhoti (he already wears three lines of vibhuti).
put(C, "priest", recolour("sudama", {"#e8dcc0": "#f29a3a", "#c9b98f": "#e07a2a", "#f1ead8": "#ffd8a0"},
    "Shivagochariyar: the kind old temple priest at Kalahasti, saffron dhoti, three lines of vibhuti. Drawn with respect."))

# The Shivalinga with gentle eyes; one of them has a big teardrop (the test in the story, told without blood).
lg = (C / "shivalinga.svg").read_text()
EYES = ('<g><ellipse cx="262" cy="216" rx="20" ry="14" fill="#fff"/><circle cx="262" cy="216" r="8" fill="#1d1410"/>'
        '<ellipse cx="338" cy="216" rx="20" ry="14" fill="#fff"/><circle cx="338" cy="216" r="8" fill="#1d1410"/></g>')
TEAR = '<path d="M340 234 Q330 256 340 270 Q350 256 340 234 Z" fill="#8fd0ff" stroke="#4a9ad0" stroke-width="3"/>'
put(C, "shivalinga-eyes", lg.replace("A Shivalinga on its base", "The Kalahasti Shivalinga with two gentle eyes; one eye has a teardrop", 1)
    .replace("</svg>", "  " + EYES + "\n  " + TEAR + "\n</svg>", 1))

put(C, "spider", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 360" width="400" height="360">
  <!-- A small, friendly cartoon spider (Sri) with its web: one of the three devotees of Srikalahasti. Not scary. -->
  <g stroke="#c8d0dc" stroke-width="3" fill="none" opacity="0.8">
    <path d="M200 10 L200 120"/><circle cx="200" cy="200" r="150"/><circle cx="200" cy="200" r="100"/><circle cx="200" cy="200" r="50"/>
    <path d="M50 200 L350 200 M200 50 L200 350 M94 94 L306 306 M306 94 L94 306"/>
  </g>
  <g stroke="#3a3040" stroke-width="10" stroke-linecap="round" fill="none">
    <path d="M170 200 Q120 160 100 190"/><path d="M168 214 Q110 210 96 240"/><path d="M172 228 Q130 250 120 280"/><path d="M176 190 Q140 140 150 120"/>
    <path d="M230 200 Q280 160 300 190"/><path d="M232 214 Q290 210 304 240"/><path d="M228 228 Q270 250 280 280"/><path d="M224 190 Q260 140 250 120"/>
  </g>
  <ellipse cx="200" cy="230" rx="44" ry="50" fill="#5a4a6a"/>
  <circle cx="200" cy="180" r="34" fill="#6a5a7a"/>
  <g id="eyes-open"><circle cx="188" cy="176" r="10" fill="#fff"/><circle cx="212" cy="176" r="10" fill="#fff"/><circle cx="190" cy="178" r="5" fill="#1d1410"/><circle cx="214" cy="178" r="5" fill="#1d1410"/></g>
  <g id="eyes-closed"><path d="M180 178 Q188 184 196 178 M204 178 Q212 184 220 178" stroke="#1d1410" stroke-width="4" fill="none"/></g>
  <path d="M190 196 Q200 204 210 196" stroke="#ffd0e0" stroke-width="4" fill="none" stroke-linecap="round"/>
</svg>
""")

# A plain elephant (the 'Hasti' of Srikalahasti): Gajendra without his royal cloth and headpiece.
put(C, "elephant", recolour("gajendra", {"#c0392b": "#9aa3b2", "#ffd447": "#9aa3b2"},
    "A gentle grey elephant (Hasti) who brought water and flowers to the Shivalinga. Side view facing right."))

put(B, "kalahasti-forest", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- The forest hill at Kalahasti long ago (illustrated): a rocky hill, tall trees and a small open stone shrine (the Shivalinga is drawn as a character). -->
  <defs><linearGradient id="kf-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#9fd6c8"/><stop offset="100%" stop-color="#f2f0d8"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#kf-sky)"/>
  <path d="M200 700 Q500 260 900 300 Q1300 240 1700 700 Z" fill="#a08a6a"/>
  <path d="M600 420 Q800 340 1000 360 M1100 360 Q1300 330 1450 460" stroke="#8a7458" stroke-width="10" fill="none"/>
  <path d="M0 640 Q960 590 1920 640 L1920 1080 L0 1080 Z" fill="#5f9a4a"/>
  <path d="M0 780 Q960 740 1920 780 L1920 1080 L0 1080 Z" fill="#4f8a3a"/>
  <g fill="#6a4a2a"><rect x="130" y="300" width="40" height="420"/><rect x="1730" y="280" width="44" height="440"/><rect x="420" y="420" width="30" height="280"/></g>
  <g fill="#2f6a2f"><circle cx="150" cy="300" r="140"/><circle cx="60" cy="400" r="100"/><circle cx="260" cy="380" r="100"/>
    <circle cx="1750" cy="280" r="150"/><circle cx="1880" cy="400" r="110"/><circle cx="1620" cy="380" r="100"/><circle cx="435" cy="420" r="90"/></g>
  <g transform="translate(1180 470)">
    <rect x="0" y="0" width="22" height="200" fill="#9a8a72"/><rect x="238" y="0" width="22" height="200" fill="#9a8a72"/>
    <path d="M-30 0 L290 0 L260 -50 L0 -50 Z" fill="#b8a888"/>
    <path d="M60 200 L200 200 L200 214 L60 214 Z" fill="#8a7a62"/>
  </g>
  <g fill="#ff8fb0"><circle cx="600" cy="800" r="10"/><circle cx="640" cy="820" r="10"/><circle cx="1500" cy="860" r="10"/></g>
  <g fill="#ffd447"><circle cx="620" cy="790" r="6"/><circle cx="1520" cy="850" r="6"/><circle cx="300" cy="900" r="8"/></g>
</svg>
""")

put(B, "srikalahasti", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Srikalahasti temple, Tirupati district, Andhra Pradesh (illustrated): the tall white gopuram at the foot of a rocky hill,
       a small Kannappa shrine on the hilltop, and the Swarnamukhi river in front. -->
  <defs><linearGradient id="sk-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#86c4ec"/><stop offset="100%" stop-color="#fff2d6"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sk-sky)"/>
  <path d="M900 620 Q1100 220 1380 240 Q1640 260 1920 560 L1920 640 L900 640 Z" fill="#a8906c"/>
  <g transform="translate(1390 200)"><rect x="-40" y="0" width="80" height="50" fill="#f4ead6" stroke="#b8925a" stroke-width="4"/>
    <path d="M-50 0 L0 -40 L50 0 Z" fill="#efe0c0" stroke="#b8925a" stroke-width="4"/><path d="M0 -40 L0 -70" stroke="#8a5a2a" stroke-width="4"/><path d="M0 -70 L30 -62 L0 -54 Z" fill="#f08a24"/></g>
  <path d="M1280 250 L1300 640" stroke="#8a7458" stroke-width="8" stroke-dasharray="18 14"/>
  <rect x="0" y="560" width="1920" height="140" fill="#f0e2c4"/>
  <path d="M0 560 L1920 560" stroke="#c8a870" stroke-width="10"/>
  <g stroke="#d84a3a" stroke-width="12"><path d="M0 600 L560 600 M880 600 L1920 600"/></g>
  <g stroke="#fff6e8" stroke-width="12"><path d="M0 626 L560 626 M880 626 L1920 626"/></g>
  <g transform="translate(720 0)">
    <path d="M-170 700 L-170 560 L170 560 L170 700 Z" fill="#f6efe0" stroke="#b8925a" stroke-width="6"/>
    <rect x="-56" y="580" width="112" height="120" rx="56" fill="#5a3a24"/>
    <path d="M-160 560 L-120 150 L120 150 L160 560 Z" fill="#faf4e6" stroke="#b8925a" stroke-width="6"/>
    <g stroke="#b8925a" stroke-width="5"><path d="M-156 512 L156 512"/><path d="M-151 464 L151 464"/><path d="M-146 416 L146 416"/><path d="M-141 368 L141 368"/>
      <path d="M-136 320 L136 320"/><path d="M-131 272 L131 272"/><path d="M-126 224 L126 224"/><path d="M-121 176 L121 176"/></g>
    <g fill="#e0c088"><rect x="-90" y="476" width="26" height="26"/><rect x="-13" y="476" width="26" height="26"/><rect x="64" y="476" width="26" height="26"/>
      <rect x="-80" y="330" width="24" height="24"/><rect x="-12" y="330" width="24" height="24"/><rect x="56" y="330" width="24" height="24"/><rect x="-11" y="188" width="22" height="22"/></g>
    <path d="M-140 150 Q-140 90 0 82 Q140 90 140 150 Z" fill="#faf4e6" stroke="#b8925a" stroke-width="6"/>
    <g fill="#e0b040"><circle cx="-90" cy="72" r="12"/><circle cx="-45" cy="64" r="12"/><circle cx="0" cy="60" r="14"/><circle cx="45" cy="64" r="12"/><circle cx="90" cy="72" r="12"/></g>
  </g>
  <path d="M0 700 L1920 700 L1920 1080 L0 1080 Z" fill="#e6d2a8"/>
  <path d="M0 840 Q960 800 1920 850 L1920 1080 L0 1080 Z" fill="#7ab4cc"/>
  <g stroke="#d8eef6" stroke-width="5" stroke-linecap="round"><path d="M200 920 L320 920"/><path d="M900 960 L1020 960"/><path d="M1500 920 L1620 920"/></g>
  <g fill="#3f8a3a"><circle cx="120" cy="520" r="80"/><circle cx="1840" cy="520" r="70"/></g>
</svg>
""")

# ---------------------------------------------------------------- Ep 28
# Kubera, the god of wealth: the Pandalam king's figure dressed all in gold and green, holding a pot of gold coins.
POT = """  <!-- Kubera's pot of treasure -->
  <g transform="translate(410 430)">
    <path d="M10 30 Q-20 90 20 130 L100 130 Q140 90 110 30 Z" fill="#e0a020" stroke="#a8700a" stroke-width="5"/>
    <rect x="20" y="16" width="80" height="18" rx="6" fill="#c8880a"/>
    <g fill="#ffe27a" stroke="#c8880a" stroke-width="3"><circle cx="40" cy="10" r="14"/><circle cx="66" cy="2" r="14"/><circle cx="88" cy="12" r="14"/></g>
  </g>
</svg>"""
kub = recolour("king", {"#fbf6ea": "#ffd447", "#2e8b57": "#d7263d"},
    "Kubera, the god of wealth: gold silk, a jewelled crown, and a pot of gold coins. Drawn with respect.")
put(C, "kubera", kub.replace("</svg>", POT, 1))

put(C, "feast", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" width="900" height="500">
  <!-- Kubera's grand feast: a long low golden table piled with banana leaves, rice, sweets, fruit and laddoos. -->
  <ellipse cx="450" cy="486" rx="430" ry="12" fill="#000" opacity="0.12"/>
  <rect x="40" y="300" width="820" height="60" rx="10" fill="#e0a020" stroke="#a8700a" stroke-width="6"/>
  <path d="M80 360 L100 480 M820 360 L800 480 M450 360 L450 480" stroke="#a8700a" stroke-width="18"/>
  <g fill="#3f9a3a"><ellipse cx="170" cy="296" rx="120" ry="22"/><ellipse cx="450" cy="296" rx="130" ry="22"/><ellipse cx="730" cy="296" rx="120" ry="22"/></g>
  <path d="M100 290 Q170 200 240 290 Z" fill="#fffaf0"/>
  <g fill="#ffa21f"><circle cx="380" cy="270" r="22"/><circle cx="420" cy="262" r="22"/><circle cx="460" cy="270" r="22"/><circle cx="400" cy="236" r="22"/><circle cx="440" cy="236" r="22"/><circle cx="420" cy="204" r="22"/></g>
  <g fill="#fff0d8" stroke="#e8c98f" stroke-width="3"><path d="M500 286 Q520 230 540 286 Z"/><path d="M540 286 Q560 230 580 286 Z"/><path d="M520 250 Q540 200 560 250 Z"/></g>
  <g><circle cx="680" cy="262" r="30" fill="#e0453a"/><circle cx="730" cy="270" r="26" fill="#ffd447"/><circle cx="770" cy="262" r="26" fill="#3fb44a"/>
    <path d="M700 240 Q740 180 790 232" stroke="#ffd447" stroke-width="22" fill="none" stroke-linecap="round"/></g>
  <g fill="#c8880a"><ellipse cx="300" cy="280" rx="40" ry="16"/><ellipse cx="610" cy="280" rx="40" ry="16"/></g>
  <g fill="#7a3a1a"><circle cx="290" cy="270" r="6"/><circle cx="310" cy="272" r="6"/><circle cx="600" cy="270" r="6"/><circle cx="620" cy="272" r="6"/></g>
</svg>
""")

put(C, "feast-empty", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" width="900" height="500">
  <!-- The same golden table after Ganesha's meal: empty banana leaves and a few crumbs. -->
  <ellipse cx="450" cy="486" rx="430" ry="12" fill="#000" opacity="0.12"/>
  <rect x="40" y="300" width="820" height="60" rx="10" fill="#e0a020" stroke="#a8700a" stroke-width="6"/>
  <path d="M80 360 L100 480 M820 360 L800 480 M450 360 L450 480" stroke="#a8700a" stroke-width="18"/>
  <g fill="#3f9a3a"><ellipse cx="170" cy="296" rx="120" ry="22"/><ellipse cx="450" cy="296" rx="130" ry="22"/><ellipse cx="730" cy="296" rx="120" ry="22"/></g>
  <g fill="#fffaf0"><circle cx="160" cy="292" r="4"/><circle cx="440" cy="290" r="4"/><circle cx="720" cy="292" r="4"/></g>
</svg>
""")

put(C, "puffed-rice", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">
  <!-- A small clay bowl of puffed rice (pori / murmura), given with love. -->
  <ellipse cx="200" cy="286" rx="150" ry="10" fill="#000" opacity="0.12"/>
  <g fill="#fffaf0" stroke="#e8dcc0" stroke-width="2">
    <ellipse cx="130" cy="140" rx="14" ry="9"/><ellipse cx="160" cy="120" rx="14" ry="9"/><ellipse cx="190" cy="108" rx="14" ry="9"/><ellipse cx="220" cy="112" rx="14" ry="9"/>
    <ellipse cx="250" cy="124" rx="14" ry="9"/><ellipse cx="272" cy="144" rx="14" ry="9"/><ellipse cx="150" cy="146" rx="14" ry="9"/><ellipse cx="180" cy="134" rx="14" ry="9"/>
    <ellipse cx="210" cy="136" rx="14" ry="9"/><ellipse cx="240" cy="146" rx="14" ry="9"/><ellipse cx="200" cy="90" rx="14" ry="9"/>
  </g>
  <path d="M80 150 L320 150 Q310 270 200 276 Q90 270 80 150 Z" fill="#b8643a" stroke="#8a4424" stroke-width="6"/>
  <path d="M100 190 L300 190" stroke="#e8a070" stroke-width="6"/>
</svg>
""")

put(B, "kubera-palace", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Kubera's golden palace hall in Alaka (illustrated): gold pillars, jewelled arches, piles of treasure. -->
  <rect width="1920" height="1080" fill="#fff1c8"/>
  <rect x="0" y="0" width="1920" height="140" fill="#e0a020"/>
  <g fill="#ffd447" stroke="#c8880a" stroke-width="6">
    <path d="M160 760 L160 260 Q360 120 560 260 L560 760" fill="#fff6dc"/><path d="M760 760 L760 260 Q960 100 1160 260 L1160 760" fill="#fff6dc"/><path d="M1360 760 L1360 260 Q1560 120 1760 260 L1760 760" fill="#fff6dc"/>
  </g>
  <g fill="#e0a020" stroke="#a8700a" stroke-width="5"><rect x="100" y="140" width="70" height="620"/><rect x="580" y="140" width="70" height="620"/><rect x="1060" y="140" width="70" height="620" opacity="0"/>
    <rect x="1270" y="140" width="70" height="620"/><rect x="1750" y="140" width="70" height="620"/></g>
  <g fill="#d7263d"><circle cx="360" cy="190" r="18"/><circle cx="960" cy="170" r="20"/><circle cx="1560" cy="190" r="18"/></g>
  <g fill="#3fb4a0"><circle cx="300" cy="230" r="10"/><circle cx="420" cy="230" r="10"/><circle cx="900" cy="214" r="10"/><circle cx="1020" cy="214" r="10"/><circle cx="1500" cy="230" r="10"/><circle cx="1620" cy="230" r="10"/></g>
  <path d="M0 760 L1920 760 L1920 1080 L0 1080 Z" fill="#e8c070"/>
  <g stroke="#d0a050" stroke-width="4"><path d="M0 860 L1920 860"/><path d="M0 970 L1920 970"/><path d="M300 760 L200 1080 M800 760 L760 1080 M1300 760 L1340 1080 M1700 760 L1800 1080"/></g>
  <g fill="#ffe27a" stroke="#c8880a" stroke-width="3">
    <circle cx="240" cy="740" r="18"/><circle cx="270" cy="730" r="18"/><circle cx="300" cy="742" r="18"/><circle cx="256" cy="710" r="18"/><circle cx="286" cy="708" r="18"/>
    <circle cx="1640" cy="740" r="18"/><circle cx="1670" cy="728" r="18"/><circle cx="1700" cy="742" r="18"/><circle cx="1656" cy="706" r="18"/>
  </g>
  <g fill="#c86ad0"><path d="M340 744 l14 -24 l14 24 Z"/><path d="M1600 744 l14 -24 l14 24 Z"/></g>
</svg>
""")

put(B, "kuber-bhandari", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Kuber Bhandari temple at Karnali on the Narmada, Vadodara district, Gujarat (illustrated): a white shikhara temple with
       saffron flags on the high bank, ghat steps, the wide Narmada and a small ferry boat. -->
  <defs><linearGradient id="kb-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8ec8ee"/><stop offset="100%" stop-color="#fff0d4"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#kb-sky)"/>
  <path d="M0 560 Q700 520 1920 570 L1920 640 L0 640 Z" fill="#8ab06a"/>
  <path d="M900 600 L1920 600 L1920 760 L800 760 Z" fill="#e6d2a8"/>
  <g transform="translate(1280 180)">
    <rect x="-180" y="260" width="360" height="160" fill="#faf4e6" stroke="#c8a870" stroke-width="6"/>
    <path d="M-110 260 Q-110 60 0 0 Q110 60 110 260 Z" fill="#fff8ea" stroke="#c8a870" stroke-width="6"/>
    <path d="M-70 260 Q-70 100 0 40 Q70 100 70 260" stroke="#e0c088" stroke-width="5" fill="none"/>
    <path d="M0 0 L0 -70" stroke="#8a5a2a" stroke-width="6"/><path d="M0 -70 L70 -54 L0 -38 Z" fill="#f08a24"/>
    <path d="M-150 260 Q-150 190 -110 170 L-110 260 Z M150 260 Q150 190 110 170 L110 260 Z" fill="#fff8ea" stroke="#c8a870" stroke-width="5"/>
    <rect x="-40" y="320" width="80" height="100" rx="40" fill="#7a2a20"/>
  </g>
  <g stroke="#c8b08a" stroke-width="6"><path d="M860 640 L1920 640"/><path d="M840 690 L1920 690"/><path d="M820 740 L1920 740"/></g>
  <path d="M0 760 Q960 730 1920 770 L1920 1080 L0 1080 Z" fill="#5a9cc0"/>
  <path d="M0 640 L860 640 L800 760 L0 760 Z" fill="#6aaed0"/>
  <g stroke="#d0ecf6" stroke-width="5" stroke-linecap="round"><path d="M160 700 L280 700"/><path d="M500 880 L620 880"/><path d="M1300 900 L1420 900"/><path d="M200 980 L320 980"/></g>
  <g transform="translate(420 800)"><path d="M0 0 L260 0 L220 44 L40 44 Z" fill="#7a4a2a"/><path d="M60 0 L60 -50 L200 -50 L200 0" fill="none" stroke="#5a3a1a" stroke-width="6"/>
    <path d="M50 -50 L210 -50 L190 -70 L70 -70 Z" fill="#e0453a"/></g>
  <g fill="#3f8a3a"><circle cx="1800" cy="520" r="90"/><circle cx="880" cy="540" r="60"/></g>
</svg>
""")

if __name__ == "__main__":
    print("art written")
