"""Art for Episodes 23-24. Run from channels/kathaverse.
Ep 23 Parvati's tapas and the wedding of Shiva and Parvati (Triyuginarayan, Uttarakhand; Mahashivaratri)
Ep 24 Shravan Kumar, the son who carried his parents (Shravan Kshetra, Ambedkar Nagar, Uttar Pradesh)
Characters are respectful recolours of existing art; props and backgrounds are new flat SVGs."""
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    return s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)


def eyes_always_closed(s):
    """Keep the closed eyes on for every frame (blinking never opens them)."""
    return (s.replace('id="eyes-open"', 'id="fixed-eyes-open" opacity="0"')
             .replace('id="eyes-closed"', 'id="fixed-eyes-closed"'))


def put(folder, name, svg):
    (folder / f"{name}.svg").write_text(svg)


# ---------------------------------------------------------------- Ep 23
# Parvati in tapas: simple bark-ochre clothes instead of the red saree, eyes closed in prayer.
p = recolour("parvati", {"#d81e3c": "#c4945a", "#a8102a": "#9a6a38", "#1f8a5a": "#7a5a2a"},
             "Parvati in tapas: simple ochre bark-cloth, eyes closed, praying for years in the Himalaya. Drawn with respect.")
put(C, "parvati-tapas", eyes_always_closed(p))

# The young brahmachari (Shiva in disguise) who came to test Parvati: a wandering sage in pale grey-blue.
put(C, "brahmachari", recolour("vyasa", {"#ffa53d": "#9fb4c8", "#e07a12": "#7a90a8", "#a8804f": "#8a7a6a"},
                               "A wandering sage with a white beard (Shiva in disguise, testing Parvati). Drawn with respect."))

# The wedding fire: a stone havan kund with a steady flame (the akhand dhuni at Triyuginarayan).
put(C, "wedding-fire", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
  <!-- The sacred wedding fire in a stone havan kund, like the fire that still burns at Triyuginarayan. -->
  <ellipse cx="300" cy="560" rx="240" ry="26" fill="#000" opacity="0.15"/>
  <path d="M90 420 L510 420 L470 560 L130 560 Z" fill="#8a8478"/>
  <path d="M90 420 L510 420 L500 450 L100 450 Z" fill="#a8a294"/>
  <path d="M150 470 L450 470 M170 510 L430 510" stroke="#6f6a60" stroke-width="6"/>
  <path d="M200 420 Q190 280 300 150 Q330 240 380 260 Q420 330 400 420 Z" fill="#ff8c1a"/>
  <path d="M240 420 Q236 320 300 230 Q320 300 350 320 Q370 370 360 420 Z" fill="#ffc83d"/>
  <path d="M275 420 Q272 360 300 310 Q320 360 325 420 Z" fill="#fff3b0"/>
  <path d="M180 420 L260 380 M420 420 L340 380" stroke="#5a3a1f" stroke-width="18" stroke-linecap="round"/>
</svg>
""")

put(B, "triyuginarayan", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Triyuginarayan temple, Rudraprayag, Uttarakhand (illustrated): a grey stone temple in the Kedarnath style, snowy peaks behind, the eternal fire in front. -->
  <defs><linearGradient id="ty-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8cc4ee"/><stop offset="100%" stop-color="#eaf4fb"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#ty-sky)"/>
  <path d="M0 560 L260 260 L420 420 L640 180 L880 460 L1120 220 L1360 440 L1600 200 L1920 520 L1920 700 L0 700 Z" fill="#c9d6e4"/>
  <path d="M220 310 L260 260 L300 310 L270 300 Z M600 230 L640 180 L690 240 L650 225 Z M1080 270 L1120 220 L1165 275 L1125 262 Z M1560 250 L1600 200 L1650 255 L1608 242 Z" fill="#ffffff"/>
  <path d="M0 640 Q480 560 960 620 Q1440 680 1920 600 L1920 760 L0 760 Z" fill="#4f8a4a"/>
  <path d="M0 700 Q960 660 1920 700 L1920 1080 L0 1080 Z" fill="#b8b0a0"/>
  <g transform="translate(780 260)">
    <path d="M60 520 L60 260 L180 40 L300 260 L300 520 Z" fill="#9a9488" stroke="#7a7468" stroke-width="6"/>
    <path d="M100 260 L180 90 L260 260 Z" fill="#a8a294"/>
    <path d="M90 300 L270 300 M90 360 L270 360 M90 420 L270 420" stroke="#7a7468" stroke-width="5"/>
    <path d="M180 40 L180 -10" stroke="#c8a040" stroke-width="10"/><circle cx="180" cy="-18" r="12" fill="#e0b850"/>
    <rect x="140" y="420" width="80" height="100" rx="40" fill="#3a3028"/>
    <path d="M300 520 L420 520 L420 380 L300 330 Z" fill="#8a8478" stroke="#7a7468" stroke-width="6"/>
    <path d="M60 520 L-60 520 L-60 380 L60 330 Z" fill="#8a8478" stroke="#7a7468" stroke-width="6"/>
  </g>
  <g transform="translate(1260 700)">
    <rect x="0" y="40" width="200" height="60" fill="#7a7468"/>
    <path d="M60 40 Q60 -40 100 -80 Q130 -20 140 40 Z" fill="#ff8c1a"/><path d="M80 40 Q82 -10 100 -36 Q118 0 120 40 Z" fill="#ffd447"/>
  </g>
  <path d="M1520 560 L1540 760 M1600 560 L1620 760" stroke="#5a4a3a" stroke-width="10"/>
  <path d="M1500 560 L1560 470 L1620 560 Z M1580 560 L1640 470 L1700 560 Z" fill="#2f6a3a"/>
</svg>
""")

# ---------------------------------------------------------------- Ep 24
# Shravan Kumar: a young man in a plain white dhoti and saffron sash. Recolour of Nachiketa.
put(C, "shravan", recolour("nachiketa", {"#e8a020": "#f4ecd8", "#6b1f2a": "#e07a1a"},
                           "Shravan Kumar: a kind young man in a plain white dhoti and saffron sash, who carried his blind parents on pilgrimage. Drawn with respect."))

# His blind, elderly parents: eyes always closed.
put(C, "shravan-father", eyes_always_closed(recolour("vyasa", {"#ffa53d": "#f2ead6", "#e07a12": "#d8ccb0"},
                                                     "Shravan's father: an old, blind sage in a cream shawl, seated, eyes closed. Drawn with respect.")))
put(C, "shravan-mother", eyes_always_closed(recolour("queen", {"#1d1410": "#cfcac2", "#b8102a": "#8a7a6a", "#8e1a2a": "#6a5a4a",
                                                                "#ffe27a": "#e8dcc0", "#d79a1e": "#c8b890", "#ffd447": "#d8ccb4"},
                                                     "Shravan's mother: an old, blind lady with grey hair in a plain cream saree, eyes closed. Drawn with respect.")))

# The kavad: a bamboo pole on the shoulder with a basket hanging at each end.
put(C, "kavad", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 700" width="1200" height="700">
  <!-- A kavad: a bamboo pole carried on the shoulder, with a big woven basket at each end. -->
  <ellipse cx="600" cy="680" rx="560" ry="16" fill="#000" opacity="0.1"/>
  <path d="M40 120 Q600 70 1160 120" stroke="#b8904a" stroke-width="22" fill="none" stroke-linecap="round"/>
  <path d="M140 110 L80 420 M140 110 L240 420 M1060 110 L960 420 M1060 110 L1160 420" stroke="#7a5a2a" stroke-width="6"/>
  <g fill="#c89a5a" stroke="#8a6230" stroke-width="6">
    <path d="M40 420 L280 420 L250 640 L70 640 Z"/><path d="M920 420 L1160 420 L1130 640 L950 640 Z"/>
  </g>
  <path d="M60 480 L270 480 M64 540 L262 540 M68 600 L256 600 M940 480 L1150 480 M944 540 L1142 540 M948 600 L1136 600" stroke="#8a6230" stroke-width="5"/>
</svg>
""")

# A clay water pot (Shravan filling water at the river).
put(C, "water-pot", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- A round clay water pot. -->
  <ellipse cx="200" cy="380" rx="120" ry="12" fill="#000" opacity="0.15"/>
  <circle cx="200" cy="240" r="140" fill="#b8643a"/>
  <path d="M90 200 Q200 230 310 200" stroke="#8a4a2a" stroke-width="10" fill="none"/>
  <rect x="140" y="60" width="120" height="60" rx="12" fill="#a8582f"/>
  <ellipse cx="200" cy="62" rx="70" ry="16" fill="#7a3a1f"/>
  <ellipse cx="150" cy="200" rx="30" ry="60" fill="#d08458" opacity="0.5"/>
</svg>
""")

put(B, "shravan-kshetra", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Shravan Kshetra, Ambedkar Nagar, Uttar Pradesh (illustrated): a small white temple with a saffron flag beside a quiet green pond, mango trees, fields. -->
  <defs><linearGradient id="sk-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#a6d6f2"/><stop offset="100%" stop-color="#fff2d6"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sk-sky)"/>
  <path d="M0 640 Q960 600 1920 640 L1920 1080 L0 1080 Z" fill="#9cc25a"/>
  <path d="M0 700 L1920 690 M0 760 L1920 750" stroke="#86ac48" stroke-width="6"/>
  <g transform="translate(1080 300)">
    <rect x="0" y="180" width="320" height="230" fill="#fbf6ea" stroke="#d8ccb4" stroke-width="6"/>
    <path d="M40 180 L160 0 L280 180 Z" fill="#f4ecd8" stroke="#d8ccb4" stroke-width="6"/>
    <path d="M160 0 L160 -80" stroke="#8a5a2a" stroke-width="6"/><path d="M160 -80 L220 -60 L160 -40 Z" fill="#f08a24"/>
    <rect x="120" y="280" width="80" height="130" rx="40" fill="#c0392b"/>
    <rect x="-30" y="410" width="380" height="20" fill="#e8dcc0" stroke="#c8b890" stroke-width="3"/>
  </g>
  <ellipse cx="560" cy="860" rx="420" ry="110" fill="#5a9ab8"/><ellipse cx="560" cy="850" rx="360" ry="80" fill="#7ab8d0"/>
  <path d="M260 840 L320 840 M700 880 L780 880 M480 900 L540 900" stroke="#e8f4fa" stroke-width="5" stroke-linecap="round"/>
  <rect x="140" y="440" width="40" height="260" fill="#6a4a2a"/><circle cx="160" cy="420" r="150" fill="#3f7a3a"/>
  <rect x="1660" y="420" width="40" height="280" fill="#6a4a2a"/><circle cx="1680" cy="400" r="170" fill="#4f8a44"/>
</svg>
""")

if __name__ == "__main__":
    print("art written")
