"""Art for Episodes 29-30. Run from channels/kathaverse.
Ep 29 Rama and Shabari's berries (Shabari Dham, Subir, Dang district, Gujarat)
Ep 30 Murugan teaches Shiva the meaning of Om (Swaminatha Swamy temple, Swamimalai, Tamil Nadu)
Human characters are respectful recolours of existing art; props and backgrounds are new flat SVGs."""
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")


def recolour(src, mapping, comment):
    s = (C / f"{src}.svg").read_text()
    for a, b in mapping.items():
        s = s.replace(a, b)
    return s.replace(s[s.find("<!--"):s.find("-->") + 3], f"<!-- {comment} -->", 1)


def put(folder, name, svg):
    (folder / f"{name}.svg").write_text(svg)


# ---------------------------------------------------------------- Ep 29
# Shabari: Shravan's mother's figure (old lady, grey hair) with her eyes OPEN, in an earthy forest-ochre saree.
sh = recolour("shravan-mother", {"#e8dcc0": "#c98a3a", "#c8b890": "#a8682a", "#8a7a6a": "#4f7a3a", "#fbf3df": "#d9a65a"},
              "Shabari: a kind old forest woman who waited all her life for Rama. Grey hair, ochre saree, bright happy eyes. Drawn with respect.")
sh = sh.replace('id="fixed-eyes-open" opacity="0"', 'id="eyes-open"').replace('id="fixed-eyes-closed"', 'id="eyes-closed"')
sh = sh.replace('<path d="M254 174 Q271 160 290 174" stroke="#cfcac2"', '<path d="M254 174 Q271 160 290 174" stroke="#1d1410"')
sh = sh.replace('<path d="M310 174 Q329 160 346 174" stroke="#cfcac2"', '<path d="M310 174 Q329 160 346 174" stroke="#1d1410"')
sh = sh.replace('<path d="M256 178 Q271 188 288 178" stroke="#cfcac2"', '<path d="M256 178 Q271 188 288 178" stroke="#1d1410"')
sh = sh.replace('<path d="M312 178 Q329 188 344 178" stroke="#cfcac2"', '<path d="M312 178 Q329 188 344 178" stroke="#1d1410"')
put(C, "shabari", sh)

# Sage Matanga, Shabari's teacher: Vyasa's figure in a leaf-green robe.
put(C, "matanga", recolour("vyasa", {"#ffa53d": "#8fbf5a", "#e07a12": "#5f9a3a", "#c0600c": "#3f7a2a"},
    "Sage Matanga: Shabari's kind old teacher, long white beard, green forest robe, seated on his mat. Drawn with respect."))

put(C, "berry-basket", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">
  <!-- A woven leaf basket full of small red and orange wild ber fruit (jujube), the berries Shabari picked for Rama. -->
  <ellipse cx="200" cy="270" rx="150" ry="18" fill="#000" opacity="0.15"/>
  <g fill="#c0392b" stroke="#8a1f14" stroke-width="3">
    <circle cx="120" cy="120" r="26"/><circle cx="170" cy="100" r="26"/><circle cx="225" cy="98" r="26"/><circle cx="278" cy="118" r="26"/>
    <circle cx="146" cy="78" r="24"/><circle cx="200" cy="66" r="24"/><circle cx="252" cy="78" r="24"/>
  </g>
  <g fill="#f08a24" stroke="#b8600c" stroke-width="3"><circle cx="196" cy="118" r="24"/><circle cx="250" cy="130" r="22"/><circle cx="140" cy="130" r="22"/></g>
  <g fill="#fff" opacity="0.6"><circle cx="112" cy="112" r="6"/><circle cx="162" cy="92" r="6"/><circle cx="218" cy="90" r="6"/><circle cx="192" cy="58" r="5"/><circle cx="188" cy="110" r="6"/></g>
  <path d="M70 130 L330 130 L300 260 L100 260 Z" fill="#b8864a" stroke="#7a5228" stroke-width="5"/>
  <g stroke="#8a6030" stroke-width="5"><path d="M80 170 L320 170"/><path d="M90 210 L310 210"/></g>
  <g stroke="#d8a868" stroke-width="4"><path d="M130 130 L140 260"/><path d="M200 130 L200 260"/><path d="M270 130 L260 260"/></g>
  <path d="M290 100 Q320 80 330 60 Q300 70 290 100 Z" fill="#4f8a3a"/>
</svg>
""")

put(B, "shabari-dham", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Shabari Dham, Subir, Dang district, Gujarat (illustrated): a small white temple with a saffron flag on a green forest hill,
       three worshipped stones in front, forest hills all around. -->
  <defs><linearGradient id="sd-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#8ccbe8"/><stop offset="100%" stop-color="#fbf0d4"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sd-sky)"/>
  <path d="M0 560 Q300 380 620 500 Q900 360 1240 480 Q1560 360 1920 520 L1920 760 L0 760 Z" fill="#7fae6a"/>
  <path d="M0 640 Q400 520 760 600 Q1100 520 1500 600 Q1720 560 1920 620 L1920 800 L0 800 Z" fill="#5f9a4a"/>
  <path d="M760 760 Q960 420 1180 440 Q1400 460 1560 760 Z" fill="#4f8a3a"/>
  <g transform="translate(1180 300)">
    <rect x="-130" y="40" width="260" height="130" fill="#fbf5e8" stroke="#c89a5a" stroke-width="6"/>
    <rect x="-40" y="80" width="80" height="90" rx="40" fill="#6a4024"/>
    <path d="M-150 40 L150 40 L130 14 L-130 14 Z" fill="#f2e6cc" stroke="#c89a5a" stroke-width="5"/>
    <path d="M-80 14 L0 -130 L80 14 Z" fill="#fbf5e8" stroke="#c89a5a" stroke-width="6"/>
    <g stroke="#c89a5a" stroke-width="4"><path d="M-62 -18 L62 -18"/><path d="M-42 -54 L42 -54"/><path d="M-22 -90 L22 -90"/></g>
    <circle cx="0" cy="-138" r="12" fill="#e0b040"/>
    <path d="M0 -150 L0 -230" stroke="#8a5a2a" stroke-width="5"/><path d="M0 -230 L56 -214 L0 -196 Z" fill="#f08a24"/>
  </g>
  <path d="M1180 470 Q1150 600 1120 760" stroke="#c8a870" stroke-width="30" fill="none" stroke-linecap="round"/>
  <path d="M0 760 L1920 760 L1920 1080 L0 1080 Z" fill="#6aa64e"/>
  <path d="M0 860 Q960 820 1920 860 L1920 1080 L0 1080 Z" fill="#5a9a42"/>
  <g transform="translate(560 800)">
    <ellipse cx="0" cy="40" rx="70" ry="38" fill="#9a8e80"/><ellipse cx="160" cy="50" rx="62" ry="34" fill="#8e8274"/><ellipse cx="300" cy="40" rx="66" ry="36" fill="#9a8e80"/>
    <g fill="#f08a24"><circle cx="0" cy="14" r="10"/><circle cx="160" cy="26" r="10"/><circle cx="300" cy="14" r="10"/></g>
    <g fill="#d7263d"><circle cx="0" cy="34" r="6"/><circle cx="160" cy="46" r="6"/><circle cx="300" cy="34" r="6"/></g>
  </g>
  <g fill="#6a4a2a"><rect x="120" y="360" width="40" height="460"/><rect x="1760" y="380" width="40" height="440"/></g>
  <g fill="#2f6a2f"><circle cx="140" cy="360" r="140"/><circle cx="40" cy="460" r="100"/><circle cx="260" cy="440" r="90"/>
    <circle cx="1780" cy="380" r="140"/><circle cx="1890" cy="480" r="100"/><circle cx="1660" cy="460" r="90"/></g>
  <g fill="#c0392b"><circle cx="70" cy="420" r="9"/><circle cx="200" cy="400" r="9"/><circle cx="1720" cy="430" r="9"/><circle cx="1840" cy="410" r="9"/></g>
</svg>
""")

# ---------------------------------------------------------------- Ep 30
# Lord Brahma: Vyasa's seated figure in red and gold on a pink lotus, with a golden crown and two more faces at the sides
# (Brahma is shown with four faces; the fourth is at the back).
br = recolour("vyasa", {"#ffa53d": "#e0453a", "#e07a12": "#b8102a", "#c0600c": "#8a0a1a", "#c9a173": "#ffb8cc", "#a8804f": "#e88aa8",
                        "#f3e3c3": "#ffe0ea", "#c98f60": "#e0a86a", "#b97f50": "#d0985a"},
                "Lord Brahma, the creator: four faces (three seen), golden crown, red and gold robe, seated on a pink lotus, holding the Vedas. Drawn with respect.")
SIDE = """  <!-- side faces -->
  <g><ellipse cx="262" cy="214" rx="58" ry="74" fill="#d0985a"/><path d="M214 236 Q224 310 262 330 Q296 300 300 240 Q262 262 214 236 Z" fill="#f2f2f0"/>
     <circle cx="242" cy="212" r="7" fill="#2a1a10"/><path d="M214 150 L224 104 L246 130 L262 96 L278 130 L296 108 L304 150 Z" fill="#ffd447" stroke="#c8960a" stroke-width="4"/></g>
  <g><ellipse cx="438" cy="214" rx="58" ry="74" fill="#d0985a"/><path d="M486 236 Q476 310 438 330 Q404 300 400 240 Q438 262 486 236 Z" fill="#f2f2f0"/>
     <circle cx="458" cy="212" r="7" fill="#2a1a10"/><path d="M486 150 L476 104 L454 130 L438 96 L422 130 L404 108 L396 150 Z" fill="#ffd447" stroke="#c8960a" stroke-width="4"/></g>
  <!-- head -->"""
br = br.replace("  <!-- head -->", SIDE, 1)
CROWN = """  <!-- golden crown -->
  <path d="M286 150 L296 70 L322 104 L350 52 L378 104 L404 70 L414 150 Z" fill="#ffd447" stroke="#c8960a" stroke-width="5"/>
  <circle cx="350" cy="122" r="10" fill="#d7263d"/>
  <!-- tripundra -->"""
br = br.replace("  <!-- tripundra -->", CROWN, 1)
# no ascetic's jata bun or rudraksha band under the crown
br = br.replace('<ellipse cx="350" cy="100" rx="44" ry="40" fill="#f2f2f0"/>', "")
br = br.replace('<path d="M318 100 Q350 80 382 100" stroke="#d6d6d2" stroke-width="5" fill="none"/>', "")
br = br.replace('<path d="M310 118 Q350 104 390 118" stroke="#7a3f22" stroke-width="8" stroke-dasharray="2 10" stroke-linecap="round" fill="none"/>', "")
put(C, "brahma", br)

# The sacred syllable Om, glowing (drawn with strokes, so no font is needed).
put(C, "om", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- The sacred syllable Om, glowing gold on a soft halo. Drawn as strokes. -->
  <defs><radialGradient id="om-glow"><stop offset="0%" stop-color="#fff3b0" stop-opacity="0.95"/><stop offset="100%" stop-color="#ffd447" stop-opacity="0"/></radialGradient></defs>
  <circle cx="200" cy="200" r="190" fill="url(#om-glow)"/>
  <circle cx="200" cy="210" r="130" fill="#fff8de" stroke="#e0a020" stroke-width="8"/>
  <g stroke="#c0600c" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M118 150 Q140 118 172 132 Q196 148 176 182 Q164 198 146 200 Q186 196 198 232 Q206 274 162 284 Q126 288 112 260"/>
    <path d="M190 210 Q224 176 252 200 Q278 228 262 268 Q248 300 276 302 Q300 302 304 270"/>
    <path d="M236 128 Q262 150 296 120"/>
  </g>
  <path d="M228 106 Q264 132 304 100" stroke="#c0600c" stroke-width="10" fill="none" stroke-linecap="round"/>
  <circle cx="268" cy="82" r="12" fill="#c0600c"/>
</svg>
""")

put(B, "swamimalai", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- Swaminatha Swamy temple, Swamimalai, near Kumbakonam, Tamil Nadu (illustrated): Murugan's shrine on top of a small hill
       reached by 60 steps, Shiva's shrine and gopuram at the foot, coconut palms and green paddy fields of the Kaveri delta. -->
  <defs><linearGradient id="sw-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7cc0ec"/><stop offset="100%" stop-color="#fff1d0"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#sw-sky)"/>
  <path d="M640 690 Q760 340 900 330 L1320 330 Q1460 340 1580 690 Z" fill="#7fae5a"/>
  <path d="M840 690 Q880 420 940 330 L1280 330 Q1340 420 1380 690 Z" fill="#ead8b0" stroke="#b8925a" stroke-width="6"/>
  <g fill="#c8b088"><rect x="1050" y="330" width="120" height="360"/></g>
  <g stroke="#a8885a" stroke-width="4">
    <path d="M1050 360 L1170 360 M1050 390 L1170 390 M1050 420 L1170 420 M1050 450 L1170 450 M1050 480 L1170 480 M1050 510 L1170 510 M1050 540 L1170 540 M1050 570 L1170 570 M1050 600 L1170 600 M1050 630 L1170 630 M1050 660 L1170 660"/></g>
  <g transform="translate(1110 130)">
    <rect x="-150" y="120" width="300" height="80" fill="#faf4e6" stroke="#b8925a" stroke-width="5"/>
    <path d="M-80 120 L-60 0 L60 0 L80 120 Z" fill="#ffd447" stroke="#c8960a" stroke-width="5"/>
    <g stroke="#c8960a" stroke-width="4"><path d="M-74 84 L74 84"/><path d="M-68 44 L68 44"/></g>
    <path d="M-62 0 Q0 -40 62 0 Z" fill="#ffd447" stroke="#c8960a" stroke-width="5"/>
    <circle cx="0" cy="-30" r="10" fill="#e0a020"/>
    <path d="M150 120 L150 40" stroke="#8a5a2a" stroke-width="5"/><path d="M150 40 L196 54 L150 68 Z" fill="#d7263d"/>
  </g>
  <rect x="0" y="690" width="1920" height="60" fill="#f0e2c4"/>
  <g stroke="#d84a3a" stroke-width="10"><path d="M0 704 L1920 704"/></g><g stroke="#fff6e8" stroke-width="10"><path d="M0 724 L1920 724"/></g>
  <g transform="translate(420 0)">
    <path d="M-150 760 L-150 640 L150 640 L150 760 Z" fill="#f6efe0" stroke="#b8925a" stroke-width="6"/>
    <rect x="-50" y="656" width="100" height="104" rx="50" fill="#5a3a24"/>
    <path d="M-140 640 L-104 300 L104 300 L140 640 Z" fill="#faf4e6" stroke="#b8925a" stroke-width="6"/>
    <g stroke="#b8925a" stroke-width="5"><path d="M-136 596 L136 596"/><path d="M-131 550 L131 550"/><path d="M-126 504 L126 504"/><path d="M-121 458 L121 458"/><path d="M-116 412 L116 412"/><path d="M-111 366 L111 366"/><path d="M-106 320 L106 320"/></g>
    <g fill="#e09a5a"><rect x="-80" y="560" width="24" height="24"/><rect x="-12" y="560" width="24" height="24"/><rect x="56" y="560" width="24" height="24"/><rect x="-11" y="420" width="22" height="22"/></g>
    <path d="M-124 300 Q-124 250 0 242 Q124 250 124 300 Z" fill="#faf4e6" stroke="#b8925a" stroke-width="6"/>
    <g fill="#e0b040"><circle cx="-70" cy="238" r="11"/><circle cx="-35" cy="232" r="11"/><circle cx="0" cy="228" r="13"/><circle cx="35" cy="232" r="11"/><circle cx="70" cy="238" r="11"/></g>
  </g>
  <path d="M0 750 L1920 750 L1920 1080 L0 1080 Z" fill="#e6d2a8"/>
  <path d="M0 880 Q960 850 1920 880 L1920 1080 L0 1080 Z" fill="#7fbf4a"/>
  <g stroke="#5f9a3a" stroke-width="4"><path d="M0 930 L1920 930"/><path d="M0 990 L1920 990"/><path d="M0 1050 L1920 1050"/></g>
  <g>
    <path d="M1700 760 Q1690 560 1720 420" stroke="#8a6a3a" stroke-width="18" fill="none"/>
    <g fill="#3f8a3a"><path d="M1720 420 Q1640 380 1580 430 Q1650 410 1720 420 Z"/><path d="M1720 420 Q1800 380 1860 430 Q1790 410 1720 420 Z"/>
      <path d="M1720 420 Q1680 350 1620 340 Q1690 380 1720 420 Z"/><path d="M1720 420 Q1770 350 1830 340 Q1760 380 1720 420 Z"/></g>
    <path d="M140 760 Q130 600 160 480" stroke="#8a6a3a" stroke-width="16" fill="none"/>
    <g fill="#3f8a3a"><path d="M160 480 Q90 440 30 490 Q100 470 160 480 Z"/><path d="M160 480 Q230 440 290 490 Q220 470 160 480 Z"/>
      <path d="M160 480 Q120 410 70 400 Q130 440 160 480 Z"/><path d="M160 480 Q200 410 260 400 Q200 440 160 480 Z"/></g>
  </g>
</svg>
""")

if __name__ == "__main__":
    print("art for 29-30 written")
