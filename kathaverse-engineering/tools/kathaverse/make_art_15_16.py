"""Art for Episodes 15-16: Goddess Ekadashi, Kaliya the serpent, Yamuna bank, Kaliya Ghat, Srirangam.
Run from channels/kathaverse."""
import math
from pathlib import Path

C, B = Path("characters"), Path("backgrounds")

# ---- Goddess Ekadashi: a radiant warrior goddess born from Vishnu's light (recoloured queen + halo + sword)
q = (C / "queen.svg").read_text()
for a, b in {"#fbf3df": "#ffe9a8", "#eadfc4": "#f5c542", "#b8102a": "#2f7fd8", "#b0263a": "#1f5fbf", "#8e1a2a": "#16457f"}.items():
    q = q.replace(a, b)
halo = ('<circle cx="300" cy="170" r="150" fill="#fff3c0" opacity="0.6"/><circle cx="300" cy="170" r="118" fill="#ffe27a" opacity="0.45"/>'
        '')
q = q.replace("<ellipse", halo + "\n  <ellipse", 1)
(C / "ekadashi.svg").write_text(q)

# ---- Kaliya: a big many-hooded serpent rising from the water. Grumpy, not scary.
hoods = []
for i, (x, y) in enumerate([(300, 150), (190, 200), (410, 200), (110, 290), (490, 290)]):
    s = 1.0 if i == 0 else 0.82
    hoods.append(f'''<g transform="translate({x} {y}) scale({s})">
    <ellipse cx="0" cy="0" rx="70" ry="80" fill="#3d6b4a"/><ellipse cx="0" cy="10" rx="44" ry="56" fill="#a8c68a"/>
    <g id="{'eyes-open' if i == 0 else 'e' + str(i)}"><circle cx="-22" cy="-18" r="12" fill="#ffd447"/><circle cx="22" cy="-18" r="12" fill="#ffd447"/><ellipse cx="-22" cy="-18" rx="3" ry="9" fill="#1d1410"/><ellipse cx="22" cy="-18" rx="3" ry="9" fill="#1d1410"/></g>
    {'<g id="eyes-closed"><path d="M-34 -16 Q-22 -8 -10 -16 M10 -16 Q22 -8 34 -16" stroke="#1d1410" stroke-width="5" fill="none"/></g>' if i == 0 else ''}
    {'<g id="mouth-open"><path d="M-20 26 Q0 50 20 26 Z" fill="#6b1f2a"/><path d="M0 40 L-6 60 M0 40 L6 60" stroke="#d7263d" stroke-width="4"/></g><g id="mouth-closed"><path d="M-20 28 Q0 38 20 28" stroke="#1d1410" stroke-width="5" fill="none"/></g>' if i == 0 else '<path d="M-16 28 Q0 36 16 28" stroke="#1d1410" stroke-width="4" fill="none"/>'}
  </g>''')
(C / "kaliya.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="600" height="900">
  <!-- Kaliya, the many-hooded serpent of the Yamuna: green and gold, grumpy but not scary for kids. -->
  <path d="M300 860 Q180 760 260 640 Q340 520 300 380" stroke="#3d6b4a" stroke-width="120" fill="none" stroke-linecap="round"/>
  <path d="M300 860 Q180 760 260 640 Q340 520 300 380" stroke="#a8c68a" stroke-width="50" fill="none" stroke-linecap="round" stroke-dasharray="20 30"/>
  <ellipse cx="300" cy="870" rx="250" ry="30" fill="#2f7fb0" opacity="0.6"/>
  {"".join(hoods[1:])}
  {hoods[0]}
</svg>
''')


def grad(i, a, b):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{a}"/><stop offset="100%" stop-color="{b}"/></linearGradient>'


def bg(name, comment, defs, body):
    (B / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">\n  <!-- {comment} -->\n  <defs>{defs}</defs>\n{body}\n</svg>\n')


kadamba = '<g transform="translate({x} {y})"><path d="M0 0 L0 -260" stroke="#6a4a2a" stroke-width="34"/><circle cx="0" cy="-300" r="130" fill="#3f8a45"/><circle cx="-90" cy="-250" r="90" fill="#4f9a50"/><circle cx="90" cy="-250" r="90" fill="#4f9a50"/>' + "".join(f'<circle cx="{dx}" cy="{dy}" r="12" fill="#ffb02e"/>' for dx, dy in [(-60, -320), (20, -360), (70, -280), (-100, -240), (110, -220)]) + '</g>'
bg("yamuna-bank", "The Yamuna river at Vrindavan: a wide blue river, a big kadamba tree with orange flowers on the bank, cows and green fields.",
   grad("yb-sky", "#8fd0f5", "#fff4dc") + grad("yb-water", "#3a8ac0", "#1f5f90"),
   f'''  <rect width="1920" height="1080" fill="url(#yb-sky)"/>
  <path d="M0 560 Q480 520 960 550 Q1440 580 1920 540 L1920 620 L0 620 Z" fill="#7fb05a"/>
  <rect y="600" width="1920" height="260" fill="url(#yb-water)"/>
  <g stroke="#fff" stroke-width="5" opacity="0.5"><path d="M200 680 L320 680"/><path d="M900 720 L1040 720"/><path d="M1500 660 L1620 660"/><path d="M600 780 L700 780"/></g>
  <path d="M0 840 Q480 810 960 830 Q1440 850 1920 820 L1920 1080 L0 1080 Z" fill="#8fbf5a"/>
  {kadamba.format(x=300, y=860)}''')
bg("kaliya-ghat", "Kaliya Ghat in Vrindavan (illustrated): stone steps down to the river, an old kadamba tree, small shrines and flags.",
   grad("kg-sky", "#86c6f0", "#fdf3de"),
   f'''  <rect width="1920" height="1080" fill="url(#kg-sky)"/>
  <rect y="560" width="1920" height="200" fill="#3a8ac0"/>
  {"".join(f'<rect x="{200 + i * 30}" y="{760 - i * 40}" width="{1520 - i * 60}" height="40" fill="#d8c8a8" stroke="#b8a888" stroke-width="3"/>' for i in range(0, 1))}
  {"".join(f'<rect x="0" y="{760 + i * 40}" width="1920" height="40" fill="{"#d8c8a8" if i % 2 else "#cdbd9a"}"/>' for i in range(8))}
  <g transform="translate(1300 600)"><rect x="0" y="0" width="200" height="160" fill="#f5efe2" stroke="#d8ccb4" stroke-width="5"/><path d="M20 0 L100 -110 L180 0 Z" fill="#e8b04a"/><path d="M100 -110 L100 -160" stroke="#b9802a" stroke-width="5"/><path d="M100 -160 L140 -148 L100 -136 Z" fill="#f08a24"/><rect x="70" y="60" width="60" height="100" rx="30" fill="#7a4a2a"/></g>
  {kadamba.format(x=420, y=780)}''')
gop = []
for t in range(13):
    w, h = 520 * (1 - t * 0.055), 52
    y = 900 - (t + 1) * h
    gop.append(f'<rect x="{960 - w / 2:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h}" fill="{"#f2e6c8" if t % 2 else "#ead9b0"}" stroke="#c9a96a" stroke-width="3"/>')
    gop.append("".join(f'<rect x="{960 - w / 2 + 14 + k * (w - 28) / 7:.0f}" y="{y + 10:.0f}" width="{(w - 28) / 7 - 12:.0f}" height="{h - 20}" rx="5" fill="#c9a96a" opacity="0.6"/>' for k in range(7)))
bg("srirangam", "Srirangam's Rajagopuram (illustrated): the tall 13-tier temple tower and the decorated Vaikuntha Vasal gate at dawn.",
   grad("sr-sky", "#f7b47a", "#fde8c8"),
   f'''  <rect width="1920" height="1080" fill="url(#sr-sky)"/>
  <circle cx="1500" cy="300" r="80" fill="#fff0b0" opacity="0.9"/>
  {"".join(gop)}
  <path d="M800 224 Q960 150 1120 224 Z" fill="#ead9b0" stroke="#c9a96a" stroke-width="3"/>
  <g fill="#ffd447">{"".join(f'<path d="M{880 + k * 40} 196 l8 -26 l8 26 Z"/>' for k in range(5))}</g>
  <rect x="0" y="880" width="1920" height="40" fill="#f5efe2"/><g fill="#c0392b"><rect y="890" width="1920" height="10"/></g>
  <rect x="890" y="760" width="140" height="160" rx="70" fill="#5a3a20"/>
  <path d="M870 760 Q960 680 1050 760" stroke="#f08a24" stroke-width="14" stroke-dasharray="4 12" fill="none" stroke-linecap="round"/>
  <rect y="920" width="1920" height="160" fill="#d8c8a0"/>''')
