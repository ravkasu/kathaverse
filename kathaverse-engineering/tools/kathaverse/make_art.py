"""Generates the new Kathaverse character SVGs for Episodes 10-14 in the house flat-2D style.
Run from channels/kathaverse: python make_art.py  (writes characters/*.svg)."""
import re
from pathlib import Path

C = Path("characters")
GOLD = '''<linearGradient id="{p}-gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ffe27a"/><stop offset="100%" stop-color="#d79a1e"/></linearGradient>'''


def eyes(lx, rx, y, r=18, ry=21, pr=12, ink="#1d1410"):
    return f'''  <g id="eyes-open">
    <ellipse cx="{lx}" cy="{y}" rx="{r}" ry="{ry}" fill="#fff"/><ellipse cx="{rx}" cy="{y}" rx="{r}" ry="{ry}" fill="#fff"/>
    <circle cx="{lx+3}" cy="{y+3}" r="{pr}" fill="{ink}"/><circle cx="{rx+3}" cy="{y+3}" r="{pr}" fill="{ink}"/>
    <circle cx="{lx+7}" cy="{y-3}" r="4" fill="#fff"/><circle cx="{rx+7}" cy="{y-3}" r="4" fill="#fff"/>
  </g>
  <g id="eyes-closed">
    <path d="M{lx-18} {y+4} Q{lx} {y+14} {lx+18} {y+4}" stroke="{ink}" stroke-width="6" stroke-linecap="round" fill="none"/>
    <path d="M{rx-18} {y+4} Q{rx} {y+14} {rx+18} {y+4}" stroke="{ink}" stroke-width="6" stroke-linecap="round" fill="none"/>
  </g>'''


def mouth(y, w=28, lip="#6b1f2a"):
    return f'''  <g id="mouth-open">
    <path d="M{300-w} {y} Q300 {y+34} {300+w} {y} Q300 {y+10} {300-w} {y} Z" fill="{lip}"/>
  </g>
  <g id="mouth-closed">
    <path d="M{300-w+4} {y+2} Q300 {y+18} {300+w-4} {y+2}" stroke="{lip}" stroke-width="7" stroke-linecap="round" fill="none"/>
  </g>'''


# ---------------------------------------------------------------- children (krishna proportions)
def child(name, comment, skin, skin_dark, cloth, cloth2, top, sash=True, extra_back="", extra_front="",
          hands="down", tilak="vaishnava"):
    p = name[:3]
    arms = {
        "down": f'''  <path d="M225 415 Q170 470 200 540" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <circle cx="204" cy="552" r="22" fill="{skin_dark}"/>
  <path d="M375 415 Q430 470 400 540" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <circle cx="396" cy="552" r="22" fill="{skin_dark}"/>''',
        "namaste": f'''  <path d="M225 415 Q180 490 270 500" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <path d="M375 415 Q420 490 330 500" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <path d="M300 430 Q276 470 284 506 L316 506 Q324 470 300 430 Z" fill="{skin_dark}"/>''',
        "hug": f'''  <path d="M225 415 Q160 470 230 520" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <path d="M375 415 Q440 470 370 520" stroke="{skin}" stroke-width="40" stroke-linecap="round" fill="none"/>
  <circle cx="236" cy="522" r="22" fill="{skin_dark}"/><circle cx="364" cy="522" r="22" fill="{skin_dark}"/>''',
    }[hands]
    tk = {"vaishnava": '''  <path d="M290 176 L300 204 L310 176" stroke="#fffaf0" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M300 182 L300 202" stroke="#d7263d" stroke-width="4" stroke-linecap="round"/>''',
          "shaiva": '''  <g stroke="#fffaf0" stroke-width="5" stroke-linecap="round"><path d="M272 180 L328 180"/><path d="M276 191 L324 191"/><path d="M280 202 L320 202"/></g>
  <circle cx="300" cy="191" r="5" fill="#d7263d"/>'''}[tilak]
    hair = {
        "tuft": f'''  <path d="M196 240 Q186 130 300 122 Q414 130 404 240 Q392 180 300 172 Q208 180 196 240 Z" fill="#1d1410"/>
  <path d="M300 124 Q282 90 300 66 Q318 90 300 124 Z" fill="#1d1410"/>''',
        "curly": '''  <path d="M196 240 Q186 130 300 122 Q414 130 404 240 Q396 196 370 186 Q360 210 336 200 Q320 178 300 182 Q280 178 264 200 Q240 210 230 186 Q204 196 196 240 Z" fill="#1d1410"/>''',
        "crown": f'''  <path d="M196 240 Q186 130 300 122 Q414 130 404 240 Q392 180 300 172 Q208 180 196 240 Z" fill="#1d1410"/>
  <path d="M226 160 Q300 136 374 160 L366 120 L340 136 L320 100 L300 128 L280 100 L260 136 L234 120 Z" fill="url(#{p}-gold)"/>
  <circle cx="300" cy="142" r="8" fill="#d7263d"/>''',
    }[top]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="600" height="900">
  <!-- {comment} -->
  <defs>{GOLD.format(p=p)}</defs>
  <ellipse cx="300" cy="868" rx="160" ry="18" fill="#000" opacity="0.15"/>
{extra_back}
  <path d="M248 690 L240 830 L284 830 L292 690 Z" fill="{skin}"/>
  <path d="M352 690 L360 830 L316 830 L308 690 Z" fill="{skin}"/>
  <ellipse cx="260" cy="838" rx="34" ry="14" fill="{skin_dark}"/><ellipse cx="340" cy="838" rx="34" ry="14" fill="{skin_dark}"/>
  <path d="M215 560 Q300 545 385 560 L400 700 Q300 720 200 700 Z" fill="{cloth}"/>
  <path d="M202 688 Q300 708 398 688 L400 704 Q300 724 200 704 Z" fill="{cloth2}"/>
  <path d="M222 400 Q300 375 378 400 L390 570 Q300 585 210 570 Z" fill="{skin}"/>
  <path d="M208 552 Q300 572 392 552 L392 574 Q300 594 208 574 Z" fill="{cloth2}"/>
  {'<path d="M236 402 L262 396 L392 560 L366 572 Z" fill="#fff6e0"/>' if sash else ''}
  <path d="M250 410 Q300 450 350 410" stroke="#8a4a2a" stroke-width="5" stroke-dasharray="3 8" fill="none"/>
{arms}
  <rect x="282" y="340" width="36" height="50" rx="12" fill="{skin_dark}"/>
  <ellipse cx="198" cy="252" rx="18" ry="26" fill="{skin}"/><ellipse cx="402" cy="252" rx="18" ry="26" fill="{skin}"/>
  <ellipse cx="300" cy="245" rx="102" ry="112" fill="{skin}"/>
{hair}
{tk}
  <path d="M238 216 Q258 206 280 214" stroke="#1d1410" stroke-width="6" stroke-linecap="round" fill="none"/>
  <path d="M320 214 Q342 206 362 216" stroke="#1d1410" stroke-width="6" stroke-linecap="round" fill="none"/>
{eyes(258, 342, 246)}
  <path d="M300 262 Q293 282 302 286" stroke="{skin_dark}" stroke-width="5" stroke-linecap="round" fill="none"/>
  <ellipse cx="234" cy="292" rx="16" ry="9" fill="#e07a9f" opacity="0.4"/><ellipse cx="366" cy="292" rx="16" ry="9" fill="#e07a9f" opacity="0.4"/>
{mouth(308)}
{extra_front}
</svg>
'''


# ---------------------------------------------------------------- adults (king proportions)
def adult(name, comment, skin, skin_dark, lower, border, top_cloth, head, face_extra="", arms=None,
          extra_back="", extra_front="", vb="0 0 600 900"):
    p = name[:3]
    if arms is None:
        arms = f'''  <path d="M228 285 Q180 360 200 450" stroke="{skin}" stroke-width="36" stroke-linecap="round" fill="none"/>
  <circle cx="202" cy="462" r="22" fill="{skin_dark}"/>
  <path d="M372 285 Q430 340 420 420" stroke="{skin}" stroke-width="36" stroke-linecap="round" fill="none"/>
  <circle cx="420" cy="432" r="22" fill="{skin_dark}"/>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="600" height="900">
  <!-- {comment} -->
  <defs>{GOLD.format(p=p)}</defs>
  <ellipse cx="300" cy="868" rx="160" ry="16" fill="#000" opacity="0.12"/>
{extra_back}
  <path d="M255 790 L250 845 L285 845 L290 790 Z" fill="{skin}"/>
  <path d="M345 790 L350 845 L315 845 L310 790 Z" fill="{skin}"/>
  <ellipse cx="262" cy="850" rx="30" ry="12" fill="{skin_dark}"/><ellipse cx="338" cy="850" rx="30" ry="12" fill="{skin_dark}"/>
  <path d="M210 470 Q300 455 390 470 L410 800 Q300 815 190 800 Z" fill="{lower}"/>
  <path d="M192 780 Q300 796 408 780 L410 800 Q300 815 190 800 Z" fill="{border}"/>
  <path d="M225 270 Q300 250 375 270 L388 480 Q300 494 212 480 Z" fill="{skin}"/>
{top_cloth}
  <path d="M208 466 Q300 486 392 466 L392 488 Q300 506 208 488 Z" fill="{border}"/>
{arms}
  <rect x="284" y="220" width="32" height="48" rx="12" fill="{skin_dark}"/>
  <ellipse cx="226" cy="170" rx="14" ry="20" fill="{skin}"/><ellipse cx="374" cy="170" rx="14" ry="20" fill="{skin}"/>
  <ellipse cx="300" cy="165" rx="76" ry="82" fill="{skin}"/>
{head}
  <path d="M254 146 Q270 138 286 144" stroke="#1d1410" stroke-width="6" stroke-linecap="round" fill="none"/>
  <path d="M314 144 Q330 138 346 146" stroke="#1d1410" stroke-width="6" stroke-linecap="round" fill="none"/>
{eyes(270, 330, 164, r=12, ry=14, pr=8)}
  <path d="M300 176 Q294 192 302 195" stroke="{skin_dark}" stroke-width="4" stroke-linecap="round" fill="none"/>
{face_extra}
  <g id="mouth-open"><path d="M286 214 Q300 234 314 214 Q300 220 286 214 Z" fill="#6b1f1f"/></g>
  <g id="mouth-closed"><path d="M288 216 Q300 224 312 216" stroke="#6b1f1f" stroke-width="5" stroke-linecap="round" fill="none"/></g>
{extra_front}
</svg>
'''


def crown(p):
    return f'''  <path d="M226 155 Q230 100 300 96 Q370 100 374 155 Q360 120 300 118 Q240 120 226 155 Z" fill="#1d1410"/>
  <path d="M232 112 Q300 92 368 112 L356 40 Q300 20 244 40 Z" fill="url(#{p}-gold)"/>
  <path d="M300 -10 L322 34 Q300 46 278 34 Z" fill="url(#{p}-gold)"/>
  <circle cx="300" cy="78" r="11" fill="#d7263d" stroke="#fff3c0" stroke-width="3"/>
  <circle cx="262" cy="86" r="6" fill="#2e8b57"/><circle cx="338" cy="86" r="6" fill="#2e8b57"/>'''


def write(name, svg):
    (C / f"{name}.svg").write_text(svg)


# ---- Prahlada: small devotee boy, yellow dhoti, tuft, folded hands
write("prahlada", child("prahlada", "Little Prahlada: a gentle boy devotee of Vishnu, yellow dhoti, hands folded in prayer.",
                        "#c98c5c", "#a86f45", "#ffd447", "#2f7fd8", "tuft", hands="namaste"))
# ---- Dhruva: young prince, small crown, blue dhoti
write("dhruva", child("dhruva", "Young Prince Dhruva: five years old, small gold crown, sky-blue dhoti.",
                      "#c98c5c", "#a86f45", "#5fa8e8", "#ffd447", "crown", hands="down"))
write("dhruva-praying", child("dhruva-praying", "Prince Dhruva praying in the forest, eyes calm, hands folded.",
                              "#c98c5c", "#a86f45", "#5fa8e8", "#ffd447", "crown", hands="namaste"))
# ---- Markandeya: boy sage, saffron dhoti, Shaiva tilak, rudraksha
rud = '''  <path d="M246 404 Q300 470 354 404" stroke="#7a3a1a" stroke-width="10" stroke-dasharray="1 13" stroke-linecap="round" fill="none"/>'''
write("markandeya", child("markandeya", "Young Markandeya: sixteen-year-old boy sage, saffron dhoti, rudraksha, Shaiva tilak.",
                          "#c98c5c", "#a86f45", "#f08a24", "#c0392b", "tuft", sash=True, hands="namaste",
                          tilak="shaiva", extra_front=rud))
write("markandeya-hug", child("markandeya-hug", "Markandeya with arms out, hugging the Shivalinga.",
                              "#c98c5c", "#a86f45", "#f08a24", "#c0392b", "tuft", sash=True, hands="hug",
                              tilak="shaiva", extra_front=rud))

# ---- Sudama: thin poor brahmin, plain white dhoti, patched shawl, topknot, rice bundle
sud_head = '''  <path d="M226 150 Q232 104 300 100 Q368 104 374 150 Q352 126 300 124 Q248 126 226 150 Z" fill="#3a2a20" opacity="0.9"/>
  <path d="M300 100 Q286 70 300 52 Q314 70 300 100 Z" fill="#3a2a20"/>
  <g stroke="#fffaf0" stroke-width="5" stroke-linecap="round"><path d="M276 118 L324 118"/><path d="M280 128 L320 128"/></g>'''
sud_cloth = '''  <path d="M225 272 L262 266 L390 470 L360 484 Z" fill="#e8dcc0"/>
  <rect x="300" y="360" width="30" height="26" fill="#cbb994" transform="rotate(35 315 373)"/>
  <path d="M246 286 L352 470" stroke="#fff" stroke-width="3"/>'''
sud_face = '''  <path d="M262 206 Q300 250 338 206 Q340 240 300 262 Q260 240 262 206 Z" fill="#9a9088"/>'''
bundle = '''  <path d="M392 418 Q420 400 448 418 Q462 446 420 456 Q384 450 392 418 Z" fill="#c7b08a" stroke="#8a6a40" stroke-width="4"/>
  <path d="M410 410 Q420 394 432 410" stroke="#8a6a40" stroke-width="5" fill="none"/>'''
write("sudama", adult("sudama", "Sudama: Krishna's poor, kind childhood friend. Simple white dhoti, old patched shawl, grey beard, a little cloth bundle of rice.",
                      "#b57a4c", "#a86f45", "#f1ead8", "#c9b98f", sud_cloth, sud_head, face_extra=sud_face,
                      extra_front=bundle))
write("sudama-rich", adult("sudama-rich", "Sudama after Krishna's blessing: same kind face, now in silk with a gold border.",
                           "#b57a4c", "#a86f45", "#fbf6ea", "url(#sud-gold)",
                           '  <path d="M225 272 L262 266 L390 470 L360 484 Z" fill="#e8743b"/>', sud_head, face_extra=sud_face))

# ---- Vishnu: four arms, blue, crown, conch, chakra, mace, lotus
vi_arms = '''  <path d="M228 285 Q160 300 140 220" stroke="#4a7ad0" stroke-width="32" stroke-linecap="round" fill="none"/>
  <path d="M372 285 Q440 300 460 220" stroke="#4a7ad0" stroke-width="32" stroke-linecap="round" fill="none"/>
  <circle cx="140" cy="210" r="20" fill="#3f6fc0"/><circle cx="460" cy="210" r="20" fill="#3f6fc0"/>
  <!-- chakra (right upper) and conch (left upper) -->
  <circle cx="460" cy="160" r="42" fill="none" stroke="url(#vis-gold)" stroke-width="12"/>
  <g stroke="url(#vis-gold)" stroke-width="5"><path d="M460 122 L460 198"/><path d="M422 160 L498 160"/><path d="M433 133 L487 187"/><path d="M487 133 L433 187"/></g>
  <path d="M140 150 Q112 168 126 196 Q150 206 162 184 Q170 158 140 150 Z" fill="#fffaf0" stroke="#d9cfb8" stroke-width="4"/>
  <path d="M228 300 Q180 370 200 450" stroke="#4a7ad0" stroke-width="34" stroke-linecap="round" fill="none"/>
  <circle cx="202" cy="462" r="22" fill="#3f6fc0"/>
  <path d="M372 300 Q430 350 420 420" stroke="#4a7ad0" stroke-width="34" stroke-linecap="round" fill="none"/>
  <circle cx="420" cy="432" r="22" fill="#3f6fc0"/>
  <!-- lotus in lower left hand, mace in lower right -->
  <g fill="#f48fb1"><ellipse cx="202" cy="440" rx="12" ry="30"/><ellipse cx="184" cy="448" rx="10" ry="26" transform="rotate(-25 184 448)"/><ellipse cx="220" cy="448" rx="10" ry="26" transform="rotate(25 220 448)"/></g>
  <rect x="412" y="400" width="16" height="330" rx="7" fill="url(#vis-gold)"/>
  <circle cx="420" cy="392" r="32" fill="url(#vis-gold)"/>'''
vi_cloth = '''  <path d="M250 285 Q300 380 350 285" stroke="#ff8c4a" stroke-width="12" stroke-dasharray="2 14" stroke-linecap="round" fill="none"/>
  <path d="M258 280 Q300 330 342 280" stroke="url(#vis-gold)" stroke-width="10" fill="none"/>
  <circle cx="300" cy="332" r="12" fill="#3fa0d8" stroke="#ffe27a" stroke-width="3"/>'''
vi_back = '''  <circle cx="300" cy="170" r="150" fill="#fff3c0" opacity="0.55"/>
  <circle cx="300" cy="170" r="120" fill="#ffe27a" opacity="0.45"/>'''
write("vishnu", adult("vishnu", "Lord Vishnu: blue, four arms with conch, chakra, mace and lotus, yellow pitambar, tall crown, halo. Drawn with respect.",
                      "#4a7ad0", "#3f6fc0", "#ffd447", "url(#vis-gold)", vi_cloth, crown("vis"),
                      face_extra='''  <path d="M290 110 L300 136 L310 110" stroke="#fffaf0" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M300 116 L300 134" stroke="#d7263d" stroke-width="4"/>''',
                      arms=vi_arms, extra_back=vi_back))

# ---- Yama: dark green-blue skin, red dhoti, crown, noose (pasha). Stern but not scary.
ya_arms = '''  <path d="M228 285 Q180 360 200 450" stroke="#3f6e5a" stroke-width="38" stroke-linecap="round" fill="none"/>
  <circle cx="202" cy="462" r="24" fill="#335a4a"/>
  <path d="M372 285 Q440 320 450 250" stroke="#3f6e5a" stroke-width="38" stroke-linecap="round" fill="none"/>
  <circle cx="452" cy="240" r="24" fill="#335a4a"/>
  <!-- the noose (pasha) -->
  <path d="M452 240 Q500 300 480 380 Q440 450 470 520" stroke="#c9a36a" stroke-width="9" fill="none" stroke-linecap="round"/>
  <ellipse cx="470" cy="560" rx="44" ry="40" fill="none" stroke="#c9a36a" stroke-width="9"/>
  <rect x="192" y="300" width="16" height="530" rx="7" fill="#5a3a20"/>
  <circle cx="200" cy="292" r="30" fill="url(#yam-gold)"/>'''
ya_cloth = '''  <path d="M258 280 Q300 330 342 280" stroke="url(#yam-gold)" stroke-width="12" fill="none"/>
  <path d="M225 272 L262 266 L390 470 L360 484 Z" fill="#8e1a2a"/>'''
write("yama", adult("yama", "Yama, lord of time: dark green skin, deep red dhoti, gold crown, holding his rope noose and mace. Stern, not scary for kids.",
                    "#3f6e5a", "#335a4a", "#b0263a", "url(#yam-gold)", ya_cloth, crown("yam"),
                    face_extra='''  <path d="M268 206 Q300 194 332 206 Q300 202 268 206 Z" fill="#1d1410"/>
  <path d="M250 140 L288 150 M350 140 L312 150" stroke="#1d1410" stroke-width="9" stroke-linecap="round"/>''',
                    arms=ya_arms))

# ---- Narasimha: lion head with mane on a strong blue-gold body, gentle when calm
na_head = '''  <circle cx="300" cy="160" r="128" fill="#e8a33a"/>
  <g fill="#d4821f">''' + "".join(
    f'<ellipse cx="{300 + 118 * __import__("math").cos(a / 10 * 6.283):.0f}" cy="{160 + 118 * __import__("math").sin(a / 10 * 6.283):.0f}" rx="34" ry="24" transform="rotate({a * 36} {300 + 118 * __import__("math").cos(a / 10 * 6.283):.0f} {160 + 118 * __import__("math").sin(a / 10 * 6.283):.0f})"/>'
    for a in range(10)) + '''</g>
  <ellipse cx="300" cy="170" rx="84" ry="88" fill="#f4c264"/>
  <ellipse cx="230" cy="96" rx="20" ry="22" fill="#f4c264"/><ellipse cx="370" cy="96" rx="20" ry="22" fill="#f4c264"/>
  <path d="M236 70 Q300 40 364 70 L356 30 Q300 12 244 30 Z" fill="url(#nar-gold)"/>
  <circle cx="300" cy="52" r="9" fill="#d7263d"/>
  <ellipse cx="300" cy="214" rx="48" ry="36" fill="#fff3d6"/>
  <path d="M286 186 Q300 176 314 186 Q308 200 300 202 Q292 200 286 186 Z" fill="#5a2a14"/>'''
na_face_mask = '''  <path d="M290 110 L300 136 L310 110" stroke="#fffaf0" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M300 116 L300 134" stroke="#d7263d" stroke-width="4"/>
  <g stroke="#c9822a" stroke-width="3"><path d="M262 214 L226 206"/><path d="M262 222 L228 226"/><path d="M338 214 L374 206"/><path d="M338 222 L372 226"/></g>'''
na_arms = '''  <path d="M228 285 Q160 370 190 450" stroke="#e8a33a" stroke-width="42" stroke-linecap="round" fill="none"/>
  <circle cx="194" cy="462" r="26" fill="#f4c264"/>
  <g stroke="#fffaf0" stroke-width="5" stroke-linecap="round"><path d="M176 478 l-6 12"/><path d="M190 484 l-2 13"/><path d="M204 482 l3 12"/></g>
  <path d="M372 285 Q440 370 410 450" stroke="#e8a33a" stroke-width="42" stroke-linecap="round" fill="none"/>
  <circle cx="406" cy="462" r="26" fill="#f4c264"/>
  <g stroke="#fffaf0" stroke-width="5" stroke-linecap="round"><path d="M392 482 l-3 12"/><path d="M406 484 l2 13"/><path d="M420 478 l6 12"/></g>'''
na_cloth = '''  <path d="M250 285 Q300 380 350 285" stroke="#ff8c4a" stroke-width="12" stroke-dasharray="2 14" stroke-linecap="round" fill="none"/>
  <path d="M258 280 Q300 330 342 280" stroke="url(#nar-gold)" stroke-width="10" fill="none"/>'''
na = adult("narasimha", "Lord Narasimha: Vishnu as the lion-man. Lion head with a golden mane and crown, human body, yellow pitambar. Powerful but kind-eyed for kids.",
           "#e8a33a", "#d4821f", "#ffd447", "url(#nar-gold)", na_cloth, na_head, face_extra=na_face_mask, arms=na_arms,
           extra_back='  <circle cx="300" cy="200" r="190" fill="#fff3c0" opacity="0.5"/>')
# the adult template's head ellipse/ears are covered by the mane; mouth sits on the muzzle
na = na.replace('<g id="mouth-open"><path d="M286 214 Q300 234 314 214 Q300 220 286 214 Z" fill="#6b1f1f"/></g>',
                '<g id="mouth-open"><path d="M276 226 Q300 262 324 226 Q300 236 276 226 Z" fill="#7a1f1f"/><path d="M282 228 l6 12 l6 -10 M306 228 l6 10 l6 -12" fill="#fff"/></g>')
na = na.replace('<g id="mouth-closed"><path d="M288 216 Q300 224 312 216" stroke="#6b1f1f" stroke-width="5" stroke-linecap="round" fill="none"/></g>',
                '<g id="mouth-closed"><path d="M280 230 Q290 240 300 230 Q310 240 320 230" stroke="#5a2a14" stroke-width="5" stroke-linecap="round" fill="none"/></g>')
na = na.replace('  <path d="M300 176 Q294 192 302 195" stroke="#d4821f" stroke-width="4" stroke-linecap="round" fill="none"/>\n', '', 1)
write("narasimha", na)

# ---- Hiranyakashipu: recolour of the asura chief to a proud gold-and-crimson demon king
hk = (C / "asura.svg").read_text()
for a, b in {"#8a6ab0": "#c0544a", "#6a4a90": "#9e3a34", "#7a5aa0": "#b04a40", "#4a2a6a": "#5a1a14",
             "#5a3a80": "#7a2a24", "#d7263d": "#2b2b6e", "as-skin": "hk-skin", "as-gold": "hk-gold"}.items():
    hk = hk.replace(a, b)
hk = hk.replace("An asura chief: big, strong, a little grumpy but not scary for kids. Curled moustache, crown, small horns, a mace.",
                "Hiranyakashipu, the proud demon king: big, red-skinned, gold crown and mace. Grumpy, not scary for kids.")
write("hiranyakashipu", hk)

# ---- Queen Suruchi: recolour of the queen (purple and gold) so she reads as a different person
qs = (C / "queen.svg").read_text()
for a, b in {"#fbf3df": "#8e44ad", "#eadfc4": "#6c3483", "#b8102a": "#f1c40f", "#b0263a": "#d4ac0d"}.items():
    qs = qs.replace(a, b)
write("queen-suruchi", qs)

# ---- young Sudama (school days at Sandipani's ashram) and little Krishna reuse
write("sudama-young", child("sudama-young", "Young Sudama at Sandipani's school: a thin, gentle boy in a plain white dhoti with a tuft.",
                            "#b57a4c", "#a86f45", "#f1ead8", "#c9b98f", "tuft", hands="down"))
