"""Art for Episodes 25-26. Run from channels/kathaverse.
Ep 25 Andal, the girl who sang for Vishnu (Srivilliputhur Andal temple, Virudhunagar, Tamil Nadu; Margazhi)
Ep 26 Gajendra Moksha, the elephant who called for help (Kaunhara Ghat and Hariharnath temple, Sonepur, Bihar)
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


# ---------------------------------------------------------------- Ep 25
# Andal: a young girl-poet in a green silk saree with a pink blouse, and her famous green parrot on her hand.
PARROT = """  <!-- Andal's green parrot, sitting on her hand -->
  <g transform="translate(372 372)">
    <path d="M20 70 Q-4 110 6 150 L22 150 Q20 112 40 78 Z" fill="#2f8f3a"/>
    <ellipse cx="34" cy="52" rx="30" ry="40" fill="#3fb44a"/>
    <circle cx="40" cy="12" r="22" fill="#3fb44a"/>
    <path d="M58 6 Q78 12 70 30 Q62 24 56 22 Z" fill="#e0453a"/>
    <circle cx="46" cy="6" r="4" fill="#1d1410"/>
    <path d="M18 44 Q30 70 54 64" stroke="#2f8f3a" stroke-width="5" fill="none"/>
    <path d="M24 92 L30 100 M40 92 L46 100" stroke="#e0a030" stroke-width="5" stroke-linecap="round"/>
  </g>
</svg>"""
andal = recolour("savitri", {"#d9473a": "#2f9a5a", "#2e6b3f": "#e0457a", "#5fae72": "#ffd447"},
                 "Andal (Kodhai): a young girl-poet in a green silk saree and pink blouse, with her green parrot. Drawn with respect.")
put(C, "andal", andal.replace("</svg>", PARROT, 1))

# Periyalvar (Vishnuchittar): Andal's father, a kind old garland-maker. Sudama's figure with a yellow shawl,
# a Vaishnava namam on the forehead and a basket of flowers instead of the rice bundle.
p = recolour("sudama", {"#e8dcc0": "#f2c94c", "#c9b98f": "#d9a52a"},
             "Periyalvar (Vishnuchittar): Andal's father, an old Vaishnava devotee who made flower garlands for the temple. Drawn with respect.")
p = p.replace('<g stroke="#fffaf0" stroke-width="5" stroke-linecap="round"><path d="M276 118 L324 118"/><path d="M280 128 L320 128"/></g>',
              '<path d="M288 106 L294 144 L306 144 L312 106" stroke="#fffaf0" stroke-width="5" fill="none" stroke-linecap="round"/>'
              '<path d="M300 114 L300 142" stroke="#d7263d" stroke-width="4" stroke-linecap="round"/>')
basket = ('<path d="M386 420 L454 420 L444 458 L396 458 Z" fill="#c89a5a" stroke="#8a6230" stroke-width="4"/>'
          '<circle cx="402" cy="414" r="10" fill="#fff6e0"/><circle cx="422" cy="408" r="11" fill="#ff8fa8"/>'
          '<circle cx="442" cy="414" r="10" fill="#ffb03a"/><circle cx="412" cy="402" r="8" fill="#fff6e0"/>'
          '<circle cx="434" cy="400" r="8" fill="#fff6e0"/>')
i = p.find('<path d="M392 418')
j = p.find("</svg>")
p = p[:i] + basket + "\n" + p[j:]
put(C, "periyalvar", p)

put(C, "garland", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 600" width="500" height="600">
  <!-- A long temple flower garland: jasmine, marigold and tulsi leaves, tied with a red thread. -->
  <path d="M90 60 Q60 380 250 560 Q440 380 410 60" stroke="#3f8a3a" stroke-width="10" fill="none"/>
  <g fill="#fff6e0" stroke="#e8dcc0" stroke-width="2">
    <circle cx="92" cy="100" r="18"/><circle cx="90" cy="180" r="18"/><circle cx="100" cy="260" r="18"/><circle cx="120" cy="340" r="18"/>
    <circle cx="408" cy="100" r="18"/><circle cx="410" cy="180" r="18"/><circle cx="400" cy="260" r="18"/><circle cx="380" cy="340" r="18"/>
  </g>
  <g fill="#ffa21f"><circle cx="90" cy="140" r="20"/><circle cx="94" cy="220" r="20"/><circle cx="108" cy="300" r="20"/><circle cx="140" cy="410" r="22"/>
    <circle cx="410" cy="140" r="20"/><circle cx="406" cy="220" r="20"/><circle cx="392" cy="300" r="20"/><circle cx="360" cy="410" r="22"/></g>
  <g fill="#ff6f8f"><circle cx="160" cy="450" r="20"/><circle cx="340" cy="450" r="20"/><circle cx="200" cy="500" r="20"/><circle cx="300" cy="500" r="20"/></g>
  <circle cx="250" cy="540" r="26" fill="#ffa21f"/>
  <path d="M236 566 L230 598 M264 566 L270 598" stroke="#d7263d" stroke-width="6" stroke-linecap="round"/>
  <path d="M70 60 L110 60 M390 60 L430 60" stroke="#d7263d" stroke-width="10" stroke-linecap="round"/>
</svg>
""")

put(C, "tulsi", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700" width="500" height="700">
  <!-- A tulsi (holy basil) plant growing in a square painted stand, as in Indian homes and temple gardens. -->
  <ellipse cx="250" cy="680" rx="200" ry="16" fill="#000" opacity="0.12"/>
  <path d="M110 420 L390 420 L370 680 L130 680 Z" fill="#f4e6c8" stroke="#c8a870" stroke-width="6"/>
  <path d="M110 420 L390 420 L384 460 L116 460 Z" fill="#d7263d"/>
  <circle cx="250" cy="560" r="34" fill="none" stroke="#d7263d" stroke-width="8"/><circle cx="250" cy="560" r="10" fill="#ffb03a"/>
  <g stroke="#3f7a2a" stroke-width="8" fill="none"><path d="M250 420 L250 140"/><path d="M250 340 Q190 300 160 240"/>
    <path d="M250 300 Q310 260 340 200"/><path d="M250 230 Q200 200 190 150"/></g>
  <g fill="#4f9a3a">
    <ellipse cx="160" cy="232" rx="34" ry="20"/><ellipse cx="200" cy="280" rx="34" ry="20"/><ellipse cx="300" cy="250" rx="34" ry="20"/>
    <ellipse cx="342" cy="196" rx="34" ry="20"/><ellipse cx="190" cy="146" rx="32" ry="18"/><ellipse cx="250" cy="120" rx="30" ry="40"/>
    <ellipse cx="290" cy="320" rx="32" ry="18"/><ellipse cx="214" cy="372" rx="32" ry="18"/><ellipse cx="286" cy="390" rx="30" ry="16"/>
  </g>
  <g fill="#8a3a6a"><ellipse cx="250" cy="80" rx="8" ry="22"/><ellipse cx="190" cy="124" rx="6" ry="16"/><ellipse cx="344" cy="174" rx="6" ry="16"/></g>
</svg>
""")

put(B, "srivilliputhur", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Srivilliputhur Andal temple, Virudhunagar, Tamil Nadu (illustrated): the very tall many-tiered rajagopuram, temple walls and the tank. -->
  <defs><linearGradient id="sv-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7cc0ec"/><stop offset="100%" stop-color="#fff0d0"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sv-sky)"/>
  <path d="M0 720 L1920 720 L1920 1080 L0 1080 Z" fill="#e6c79a"/>
  <rect x="0" y="600" width="1920" height="140" fill="#f0e2c4"/>
  <path d="M0 600 L1920 600" stroke="#c8a870" stroke-width="10"/>
  <g stroke="#d84a3a" stroke-width="14"><path d="M0 640 L780 640 M1140 640 L1920 640"/></g>
  <g stroke="#fff6e8" stroke-width="14"><path d="M0 668 L780 668 M1140 668 L1920 668"/></g>
  <g transform="translate(960 0)">
    <path d="M-200 740 L-200 600 L200 600 L200 740 Z" fill="#efe1c2" stroke="#b8925a" stroke-width="6"/>
    <rect x="-60" y="620" width="120" height="120" rx="60" fill="#5a3a24"/>
    <path d="M-190 600 L-150 120 L150 120 L190 600 Z" fill="#f2e4c4" stroke="#b8925a" stroke-width="6"/>
    <g stroke="#b8925a" stroke-width="5" fill="none">
      <path d="M-186 552 L186 552"/><path d="M-182 504 L182 504"/><path d="M-178 456 L178 456"/><path d="M-174 408 L174 408"/>
      <path d="M-170 360 L170 360"/><path d="M-166 312 L166 312"/><path d="M-162 264 L162 264"/><path d="M-158 216 L158 216"/><path d="M-154 168 L154 168"/>
    </g>
    <g fill="#e8a24a"><rect x="-120" y="520" width="30" height="28"/><rect x="-15" y="520" width="30" height="28"/><rect x="90" y="520" width="30" height="28"/>
      <rect x="-110" y="376" width="28" height="26"/><rect x="-14" y="376" width="28" height="26"/><rect x="82" y="376" width="28" height="26"/>
      <rect x="-96" y="232" width="26" height="24"/><rect x="-13" y="232" width="26" height="24"/><rect x="70" y="232" width="26" height="24"/></g>
    <g fill="#5fae9a"><rect x="-70" y="448" width="24" height="24"/><rect x="46" y="448" width="24" height="24"/>
      <rect x="-60" y="304" width="22" height="22"/><rect x="38" y="304" width="22" height="22"/><rect x="-11" y="160" width="22" height="22"/></g>
    <path d="M-170 120 Q-170 60 0 50 Q170 60 170 120 Z" fill="#f2e4c4" stroke="#b8925a" stroke-width="6"/>
    <g fill="#e0b040"><circle cx="-110" cy="40" r="14"/><circle cx="-55" cy="32" r="14"/><circle cx="0" cy="28" r="16"/><circle cx="55" cy="32" r="14"/><circle cx="110" cy="40" r="14"/></g>
  </g>
  <rect x="320" y="420" width="220" height="180" fill="#f2e4c4" stroke="#b8925a" stroke-width="6"/>
  <path d="M300 420 L430 300 L560 420 Z" fill="#e8d6b0" stroke="#b8925a" stroke-width="6"/>
  <rect x="1400" y="440" width="200" height="160" fill="#f2e4c4" stroke="#b8925a" stroke-width="6"/>
  <path d="M1380 440 L1500 340 L1620 440 Z" fill="#e8d6b0" stroke="#b8925a" stroke-width="6"/>
  <path d="M120 600 L140 380 M1780 600 L1800 380" stroke="#6a4a2a" stroke-width="14"/>
  <path d="M60 400 Q140 300 220 400 Q140 360 60 400 Z M1720 400 Q1800 300 1880 400 Q1800 360 1720 400 Z" fill="#3f8a3a"/>
  <ellipse cx="420" cy="900" rx="360" ry="70" fill="#5a9ab8"/><ellipse cx="420" cy="892" rx="310" ry="50" fill="#7ab8d0"/>
</svg>
""")

put(B, "flower-garden", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- The temple flower garden (nandavanam) at Srivilliputhur, illustrated: flower bushes, tulsi, a small shrine and the gopuram far away. -->
  <defs><linearGradient id="fg-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ffd9a0"/><stop offset="100%" stop-color="#fff4dc"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#fg-sky)"/>
  <path d="M1500 620 L1530 300 L1630 300 L1660 620 Z" fill="#efdcb8" opacity="0.8"/>
  <path d="M1526 340 L1634 340 M1522 400 L1638 400 M1518 460 L1642 460 M1514 520 L1646 520" stroke="#c8a870" stroke-width="4" opacity="0.8"/>
  <path d="M1520 300 Q1580 260 1640 300 Z" fill="#efdcb8" opacity="0.8"/>
  <path d="M0 640 Q960 590 1920 640 L1920 1080 L0 1080 Z" fill="#7cb85a"/>
  <path d="M0 760 Q960 720 1920 760 L1920 1080 L0 1080 Z" fill="#6aa84a"/>
  <g>
    <circle cx="160" cy="620" r="110" fill="#3f8a3a"/><circle cx="420" cy="640" r="90" fill="#4f9a44"/>
    <circle cx="1240" cy="640" r="100" fill="#3f8a3a"/><circle cx="1800" cy="660" r="120" fill="#4f9a44"/>
  </g>
  <g fill="#fff6e0"><circle cx="110" cy="580" r="12"/><circle cx="180" cy="560" r="12"/><circle cx="220" cy="620" r="12"/><circle cx="140" cy="650" r="12"/>
    <circle cx="1210" cy="600" r="12"/><circle cx="1270" cy="590" r="12"/><circle cx="1300" cy="650" r="12"/></g>
  <g fill="#ffa21f"><circle cx="390" cy="610" r="16"/><circle cx="450" cy="600" r="16"/><circle cx="430" cy="670" r="16"/>
    <circle cx="1760" cy="620" r="16"/><circle cx="1840" cy="640" r="16"/><circle cx="1790" cy="700" r="16"/></g>
  <g fill="#ff6f8f"><circle cx="160" cy="600" r="10"/><circle cx="1240" cy="620" r="10"/><circle cx="1820" cy="600" r="10"/></g>
  <g transform="translate(700 450)">
    <rect x="0" y="80" width="180" height="150" fill="#f4e6c8" stroke="#c8a870" stroke-width="6"/>
    <path d="M-20 80 L90 0 L200 80 Z" fill="#e8d6b0" stroke="#c8a870" stroke-width="6"/>
    <rect x="60" y="130" width="60" height="100" rx="30" fill="#5a3a24"/>
  </g>
  <g fill="#ffd447" opacity="0.6"><circle cx="600" cy="300" r="5"/><circle cx="1000" cy="260" r="4"/><circle cx="1400" cy="320" r="5"/></g>
</svg>
""")

# ---------------------------------------------------------------- Ep 26
EYES_MOUTH = """  <g id="eyes-open"><ellipse cx="{ex}" cy="{ey}" rx="13" ry="15" fill="#fff"/><circle cx="{ex2}" cy="{ey2}" r="8" fill="#1d1410"/><circle cx="{ex3}" cy="{ey3}" r="3" fill="#fff"/></g>
  <g id="eyes-closed"><path d="M{ea} {ey} Q{ex} {eb} {ec} {ey}" stroke="#1d1410" stroke-width="5" fill="none" stroke-linecap="round"/></g>"""


def elephant(trunk_up, comment):
    eyes = EYES_MOUTH.format(ex=640, ey=230, ex2=644, ey2=232, ex3=647, ey3=228, ea=626, eb=240, ec=654)
    if trunk_up:
        trunk = ('<path d="M720 260 Q790 240 800 180 Q806 130 776 110" stroke="#8d96a6" stroke-width="64" fill="none" stroke-linecap="round"/>'
                 '<path d="M776 110 Q766 96 782 86" stroke="#8d96a6" stroke-width="40" fill="none" stroke-linecap="round"/>'
                 # the lotus held up in the trunk
                 '<g transform="translate(790 60)"><path d="M0 30 Q-30 -10 -10 -40 Q0 -10 0 30 Z" fill="#ff8fb0"/>'
                 '<path d="M0 30 Q30 -10 10 -40 Q0 -10 0 30 Z" fill="#ff8fb0"/><path d="M0 30 Q-8 -20 0 -52 Q8 -20 0 30 Z" fill="#ffc2d4"/>'
                 '<path d="M0 30 Q-44 10 -46 -10 Q-20 0 0 30 Z M0 30 Q44 10 46 -10 Q20 0 0 30 Z" fill="#ff6f96"/></g>')
    else:
        trunk = ('<path d="M720 270 Q780 320 770 420 Q764 500 800 540" stroke="#8d96a6" stroke-width="64" fill="none" stroke-linecap="round"/>'
                 '<path d="M800 540 Q820 556 836 540" stroke="#8d96a6" stroke-width="36" fill="none" stroke-linecap="round"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 700" width="900" height="700">
  <!-- {comment} -->
  <ellipse cx="420" cy="682" rx="360" ry="16" fill="#000" opacity="0.15"/>
  <path d="M120 330 Q90 380 100 440" stroke="#7a8392" stroke-width="16" fill="none" stroke-linecap="round"/>
  <path d="M96 436 L90 470 L110 466 Z" fill="#4a505c"/>
  <path d="M190 440 L180 670 L260 670 L270 460 Z" fill="#7a8392"/>
  <path d="M290 450 L290 670 L360 670 L370 460 Z" fill="#8d96a6"/>
  <path d="M120 360 Q120 200 330 170 Q560 150 650 240 Q700 330 640 440 Q560 500 330 490 Q140 480 120 360 Z" fill="#9aa3b2"/>
  <path d="M520 450 L520 670 L590 670 L600 440 Z" fill="#8d96a6"/>
  <path d="M600 430 L610 670 L680 670 L670 420 Z" fill="#7a8392"/>
  <g fill="#e8e2d6"><ellipse cx="220" cy="670" rx="44" ry="12"/><ellipse cx="325" cy="670" rx="40" ry="12"/><ellipse cx="555" cy="670" rx="40" ry="12"/><ellipse cx="645" cy="670" rx="40" ry="12"/></g>
  <!-- royal cloth on the back: Gajendra is the king of the elephants -->
  <path d="M300 170 Q420 150 520 170 L540 330 Q420 350 300 330 Z" fill="#c0392b"/>
  <path d="M300 320 Q420 340 540 320 L542 340 Q420 362 300 342 Z" fill="#ffd447"/>
  <circle cx="420" cy="250" r="26" fill="#ffd447"/><circle cx="420" cy="250" r="12" fill="#c0392b"/>
  <ellipse cx="660" cy="220" rx="110" ry="100" fill="#9aa3b2"/>
  <path d="M560 150 Q470 180 480 300 Q500 360 580 330 Q600 240 560 150 Z" fill="#8a93a2"/>
  <path d="M566 176 Q500 200 508 290 Q524 320 568 306" stroke="#c6a0a8" stroke-width="10" fill="none" opacity="0.6"/>
  <path d="M620 140 Q680 110 730 150 L690 168 Q660 150 620 164 Z" fill="#ffd447"/>
  {trunk}
  <path d="M700 300 Q760 320 790 300" stroke="#fffaf0" stroke-width="22" fill="none" stroke-linecap="round"/>
{eyes}
  <g id="mouth-closed"><path d="M680 300 Q694 310 708 300" stroke="#5a4a50" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <g id="mouth-open"><path d="M676 296 Q694 330 712 296 Q694 304 676 296 Z" fill="#8a3a4a"/></g>
</svg>
"""


put(C, "gajendra", elephant(False, "Gajendra, the gentle king of the elephants: grey, with a red and gold royal cloth and a gold headpiece. Side view facing right."))
put(C, "gajendra-lotus", elephant(True, "Gajendra holding up a pink lotus in his trunk, praying to Lord Vishnu. Side view facing right."))

put(C, "elephant-herd", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 600" width="1000" height="600">
  <!-- Gajendra's family: a mother elephant and two calves, worried, side view facing right. -->
  <ellipse cx="500" cy="585" rx="460" ry="14" fill="#000" opacity="0.12"/>
  <g transform="translate(40 60)">
    <path d="M110 330 L110 520 L170 520 L170 340 Z M380 330 L380 520 L440 520 L440 330 Z" fill="#8d96a6"/>
    <path d="M80 280 Q80 140 260 130 Q440 120 470 220 Q480 330 400 360 Q260 390 120 360 Q80 340 80 280 Z" fill="#a4adbb"/>
    <ellipse cx="480" cy="200" rx="80" ry="74" fill="#a4adbb"/>
    <path d="M410 150 Q350 180 360 260 Q390 290 430 270 Z" fill="#949dac"/>
    <path d="M540 230 Q580 300 560 380 Q556 420 584 440" stroke="#a4adbb" stroke-width="44" fill="none" stroke-linecap="round"/>
    <circle cx="500" cy="190" r="9" fill="#1d1410"/>
  </g>
  <g transform="translate(560 250) scale(0.55)">
    <path d="M110 330 L110 520 L170 520 L170 340 Z M380 330 L380 520 L440 520 L440 330 Z" fill="#9aa3b2"/>
    <path d="M80 280 Q80 140 260 130 Q440 120 470 220 Q480 330 400 360 Q260 390 120 360 Q80 340 80 280 Z" fill="#b2bac6"/>
    <ellipse cx="480" cy="200" rx="80" ry="74" fill="#b2bac6"/>
    <path d="M410 150 Q350 180 360 260 Q390 290 430 270 Z" fill="#a4adbb"/>
    <path d="M540 230 Q580 300 560 380 Q556 420 584 440" stroke="#b2bac6" stroke-width="44" fill="none" stroke-linecap="round"/>
    <circle cx="500" cy="190" r="10" fill="#1d1410"/>
  </g>
  <g transform="translate(-20 330) scale(0.45)">
    <path d="M110 330 L110 520 L170 520 L170 340 Z M380 330 L380 520 L440 520 L440 330 Z" fill="#9aa3b2"/>
    <path d="M80 280 Q80 140 260 130 Q440 120 470 220 Q480 330 400 360 Q260 390 120 360 Q80 340 80 280 Z" fill="#b2bac6"/>
    <ellipse cx="480" cy="200" rx="80" ry="74" fill="#b2bac6"/>
    <path d="M540 230 Q580 300 560 380 Q556 420 584 440" stroke="#b2bac6" stroke-width="44" fill="none" stroke-linecap="round"/>
    <circle cx="500" cy="190" r="10" fill="#1d1410"/>
  </g>
</svg>
""")

put(C, "crocodile", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 400" width="900" height="400">
  <!-- The crocodile (makara) in the lake, cartoon style, side view facing left, half in the water. Not scary: rounded snout, no blood. -->
  <ellipse cx="450" cy="380" rx="420" ry="14" fill="#000" opacity="0.1"/>
  <path d="M880 250 Q800 230 720 250 Q640 210 520 210 L300 220 Q200 200 110 236 Q60 250 40 270 Q90 300 200 296 L300 300 Q520 320 700 300 Q800 300 880 250 Z" fill="#5f8a4a"/>
  <path d="M40 270 Q90 300 200 296 L300 300 Q520 320 700 300 Q780 296 860 262 Q760 320 520 336 Q300 336 200 318 Q90 316 40 270 Z" fill="#c8d28a"/>
  <g fill="#4a7038"><path d="M360 214 l20 -28 l20 26 Z"/><path d="M440 212 l20 -28 l20 26 Z"/><path d="M520 212 l20 -26 l20 26 Z"/>
    <path d="M600 216 l18 -24 l18 24 Z"/><path d="M680 230 l16 -20 l16 22 Z"/></g>
  <path d="M60 262 L200 262" stroke="#3f5f30" stroke-width="5"/>
  <g fill="#fffaf0"><path d="M80 262 l8 10 l8 -10 Z"/><path d="M120 262 l8 10 l8 -10 Z"/><path d="M160 262 l8 10 l8 -10 Z"/></g>
  <circle cx="230" cy="214" r="26" fill="#5f8a4a"/>
  <g id="eyes-open"><circle cx="230" cy="210" r="14" fill="#ffe680"/><ellipse cx="226" cy="210" rx="4" ry="10" fill="#1d1410"/></g>
  <g id="eyes-closed"><path d="M216 212 Q230 220 244 212" stroke="#1d1410" stroke-width="5" fill="none" stroke-linecap="round"/></g>
  <circle cx="66" cy="246" r="6" fill="#3f5f30"/>
  <path d="M300 300 L280 350 L320 350 Z M620 304 L600 352 L640 352 Z" fill="#4a7038"/>
  <!-- water line over the lower body -->
  <path d="M0 300 Q60 290 120 300 Q180 310 240 300 Q300 290 360 300 Q420 310 480 300 Q540 290 600 300 Q660 310 720 300 Q780 290 840 300 Q870 305 900 300 L900 400 L0 400 Z" fill="#3a8ab0" opacity="0.75"/>
</svg>
""")

put(C, "chakra", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- Lord Vishnu's Sudarshana chakra: a shining golden spinning disc. -->
  <circle cx="200" cy="200" r="190" fill="#fff3b0" opacity="0.45"/>
  <circle cx="200" cy="200" r="150" fill="#ffc83d" stroke="#d79a1e" stroke-width="10"/>
  <circle cx="200" cy="200" r="110" fill="#ffe27a"/>
  <g stroke="#d79a1e" stroke-width="10" stroke-linecap="round">
    <path d="M200 100 L200 300"/><path d="M100 200 L300 200"/><path d="M130 130 L270 270"/><path d="M270 130 L130 270"/>
  </g>
  <circle cx="200" cy="200" r="30" fill="#d79a1e"/>
  <g fill="#ffc83d"><path d="M200 30 l14 24 l-28 0 Z"/><path d="M370 200 l-24 14 l0 -28 Z"/><path d="M200 370 l-14 -24 l28 0 Z"/><path d="M30 200 l24 -14 l0 28 Z"/>
    <path d="M320 80 l-6 27 l-20 -20 Z"/><path d="M320 320 l-27 -6 l20 -20 Z"/><path d="M80 320 l6 -27 l20 20 Z"/><path d="M80 80 l27 6 l-20 20 Z"/></g>
</svg>
""")

# Huhu the gandharva (the crocodile, freed from his curse): a heavenly musician. Narada's figure in sky blue and gold.
put(C, "gandharva", recolour("narada", {"#ffbf3d": "#8cc8f4", "#f29a12": "#3a78c8", "#d98a0c": "#2a5aa0", "#c0392b": "#ffd447", "#f3d58a": "#ffe27a", "#5a2f10": "#3a4a8a"},
                             "Huhu the gandharva, a heavenly musician in sky blue and gold, free of his curse. Drawn with respect."))

put(B, "trikuta-lake", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Mount Trikuta, the three-peaked mountain, and its lotus lake in a green forest (illustrated, from the Bhagavata Purana). -->
  <defs><linearGradient id="tk-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8ccaf0"/><stop offset="100%" stop-color="#eaf6ee"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#tk-sky)"/>
  <path d="M300 640 L620 200 L800 420 L960 120 L1120 420 L1300 220 L1620 640 Z" fill="#7a9a7a"/>
  <path d="M580 250 L620 200 L660 252 Z M920 170 L960 120 L1000 172 Z M1260 270 L1300 220 L1340 272 Z" fill="#f4f0e0"/>
  <path d="M0 600 Q300 520 620 600 Q960 680 1300 590 Q1640 520 1920 600 L1920 720 L0 720 Z" fill="#3f8a3a"/>
  <g fill="#2f6a2f"><circle cx="120" cy="560" r="90"/><circle cx="300" cy="580" r="70"/><circle cx="1650" cy="560" r="90"/><circle cx="1830" cy="580" r="80"/></g>
  <path d="M0 700 Q960 670 1920 700 L1920 1080 L0 1080 Z" fill="#4a9ac0"/>
  <path d="M0 760 Q960 730 1920 760 L1920 1080 L0 1080 Z" fill="#3a8ab0"/>
  <g stroke="#bfe4f4" stroke-width="5" stroke-linecap="round"><path d="M200 800 L300 800"/><path d="M800 860 L920 860"/><path d="M1400 820 L1500 820"/><path d="M500 960 L600 960"/><path d="M1600 980 L1720 980"/></g>
  <g fill="#3f8a3a"><ellipse cx="260" cy="740" rx="60" ry="16"/><ellipse cx="1500" cy="750" rx="60" ry="16"/><ellipse cx="1760" cy="900" rx="70" ry="18"/><ellipse cx="140" cy="950" rx="70" ry="18"/></g>
  <g fill="#ff8fb0"><path d="M260 736 Q240 700 260 680 Q280 700 260 736 Z"/><path d="M1500 746 Q1480 710 1500 690 Q1520 710 1500 746 Z"/><path d="M1760 896 Q1740 860 1760 840 Q1780 860 1760 896 Z"/><path d="M140 946 Q120 910 140 890 Q160 910 140 946 Z"/></g>
</svg>
""")

put(B, "sonepur-ghat", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Where the Gandak meets the Ganga, Sonepur and Hajipur, Bihar (illustrated): the Hariharnath temple on the bank, ghat steps, two rivers meeting, boats. -->
  <defs><linearGradient id="sp-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#9fd0f0"/><stop offset="100%" stop-color="#ffeccc"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sp-sky)"/>
  <path d="M0 560 L1920 560 L1920 1080 L0 1080 Z" fill="#7cb0c8"/>
  <path d="M0 800 Q300 770 560 800 L420 1080 L0 1080 Z" fill="#e8d8b0"/>
  <path d="M700 560 L1000 560 L760 1080 L460 1080 Z" fill="#9ac4d6"/>
  <path d="M0 560 Q480 540 900 560 L900 600 Q480 580 0 600 Z" fill="#c8d8a0"/>
  <g stroke="#e0f0f8" stroke-width="5" stroke-linecap="round"><path d="M200 680 L300 680"/><path d="M1400 650 L1500 650"/><path d="M640 820 L720 820"/></g>
  <g transform="translate(1320 220)">
    <rect x="0" y="180" width="320" height="220" fill="#f6efe0" stroke="#c8a870" stroke-width="6"/>
    <path d="M60 180 Q60 40 160 0 Q260 40 260 180 Z" fill="#f9e8c8" stroke="#c8a870" stroke-width="6"/>
    <path d="M100 180 Q100 80 160 40 Q220 80 220 180" stroke="#e0b060" stroke-width="5" fill="none"/>
    <path d="M160 0 L160 -60" stroke="#8a5a2a" stroke-width="6"/><path d="M160 -60 L220 -44 L160 -28 Z" fill="#f08a24"/>
    <rect x="120" y="280" width="80" height="120" rx="40" fill="#7a2a20"/>
    <path d="M-40 400 L360 400 L380 440 L-60 440 Z" fill="#e8dcc0"/>
  </g>
  <path d="M1100 1080 L1220 640 L1920 640 L1920 1080 Z" fill="#e6d2a8"/>
  <g stroke="#c8b08a" stroke-width="6"><path d="M1190 740 L1920 740"/><path d="M1162 840 L1920 840"/><path d="M1134 940 L1920 940"/><path d="M1108 1040 L1920 1040"/></g>
  <g transform="translate(420 640)"><path d="M0 0 L240 0 L200 40 L40 40 Z" fill="#7a4a2a"/><path d="M120 0 L120 -110" stroke="#5a3a1a" stroke-width="6"/><path d="M124 -104 L200 -20 L124 -20 Z" fill="#fff6e0"/></g>
  <g transform="translate(140 900)"><path d="M0 0 L200 0 L170 34 L30 34 Z" fill="#8a5a3a"/></g>
  <circle cx="1700" cy="150" r="60" fill="#fff3c0"/>
</svg>
""")

if __name__ == "__main__":
    print("art written")
