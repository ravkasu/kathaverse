"""New props and backgrounds for Kathaverse Episodes 10-14 (flat 2D, 1920x1080, house style).
Run from channels/kathaverse."""
import math
from pathlib import Path

B, C = Path("backgrounds"), Path("characters")
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">\n  <!-- {c} -->\n'


def grad(i, a, b):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{a}"/><stop offset="100%" stop-color="{b}"/></linearGradient>'


def stars(n, seed, ymax=700, op=0.9):
    import random
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.randint(0, 1920)}" cy="{r.randint(0, ymax)}" r="{r.choice([2, 2, 3, 4])}" fill="#fff" opacity="{op}"/>' for _ in range(n))


def gopuram(x, base, w, h, col="#e8b04a", tiers=6, dark="#b9802a"):
    s = []
    for t in range(tiers):
        tw = w * (1 - t * 0.12)
        th = h / tiers
        y = base - (t + 1) * th
        s.append(f'<rect x="{x - tw / 2:.0f}" y="{y:.0f}" width="{tw:.0f}" height="{th:.0f}" fill="{col}" stroke="{dark}" stroke-width="4"/>')
        for k in range(5):
            s.append(f'<rect x="{x - tw / 2 + 12 + k * (tw - 24) / 5:.0f}" y="{y + 10:.0f}" width="{(tw - 24) / 5 - 10:.0f}" height="{th - 20:.0f}" rx="6" fill="{dark}" opacity="0.5"/>')
    top = base - h
    s.append(f'<path d="M{x - w * 0.3:.0f} {top:.0f} Q{x} {top - 80:.0f} {x + w * 0.3:.0f} {top:.0f} Z" fill="{col}" stroke="{dark}" stroke-width="4"/>')
    s.append(f'<g fill="#ffd447">' + "".join(f'<path d="M{x - w * 0.2 + k * w * 0.1:.0f} {top - 40:.0f} l8 -26 l8 26 Z"/>' for k in range(5)) + '</g>')
    return "".join(s)


def W(name, comment, body, defs=""):
    (B / f"{name}.svg").write_text(HEAD.format(c=comment) + f"  <defs>{defs}</defs>\n{body}\n</svg>\n")


# ---------- Ep10: Hiranyakashipu's palace hall at twilight, with pillars and a big doorway
cols = "".join(f'<rect x="{x}" y="230" width="90" height="640" fill="url(#dp-col)"/><rect x="{x - 15}" y="210" width="120" height="30" fill="#8a2a2a"/><rect x="{x - 15}" y="860" width="120" height="30" fill="#8a2a2a"/>' for x in (120, 420, 1410, 1710))
W("demon-palace", "Hiranyakashipu's grand palace hall at twilight: red and gold pillars, a big arched doorway, sunset sky outside.", f'''
  <rect width="1920" height="1080" fill="#5a1f2a"/>
  <rect y="0" width="1920" height="200" fill="#3a1018"/>
  <path d="M760 880 L760 420 Q960 220 1160 420 L1160 880 Z" fill="url(#dp-sky)"/>
  <circle cx="960" cy="640" r="70" fill="#ffb25a" opacity="0.9"/>
  <path d="M760 880 L760 420 Q960 220 1160 420 L1160 880" stroke="url(#dp-gold)" stroke-width="24" fill="none"/>
  {cols}
  <rect x="0" y="880" width="1920" height="200" fill="url(#dp-floor)"/>
  <g stroke="#c98a2a" stroke-width="3" opacity="0.5"><path d="M0 940 L1920 940"/><path d="M0 1010 L1920 1010"/></g>
  <path d="M720 880 L1200 880 L1240 920 L680 920 Z" fill="#b8902a"/>
  <g fill="#ffd447" opacity="0.8"><circle cx="300" cy="150" r="14"/><circle cx="960" cy="120" r="18"/><circle cx="1620" cy="150" r="14"/></g>
  <path d="M0 200 Q480 260 960 200 Q1440 260 1920 200" stroke="url(#dp-gold)" stroke-width="14" fill="none"/>''',
  grad("dp-sky", "#f08a5a", "#6a3a8a") + grad("dp-col", "#c0392b", "#7a1f1f") + grad("dp-gold", "#ffe27a", "#d79a1e") + grad("dp-floor", "#8a5a3a", "#5a3a2a"))

# ---------- Ep10 real place: Ahobilam hills with the split rock (Ugra Stambham) and a small temple
W("ahobilam-hills", "Ahobilam in the Nallamala hills, Andhra Pradesh: green forested hills, the tall split rock Ugra Stambham on a peak, a small Narasimha temple.", f'''
  <rect width="1920" height="1080" fill="url(#ah-sky)"/>
  <g fill="#fff" opacity="0.85"><ellipse cx="400" cy="160" rx="170" ry="32"/><ellipse cx="1500" cy="120" rx="150" ry="28"/></g>
  <path d="M0 640 Q300 420 620 560 Q900 380 1200 520 Q1500 360 1920 560 L1920 1080 L0 1080 Z" fill="#6f9a5a"/>
  <path d="M1180 520 L1210 200 L1250 190 L1262 520 Z" fill="#8a7a6a"/>
  <path d="M1268 520 L1278 210 L1316 220 L1330 520 Z" fill="#7a6a5a"/>
  <path d="M1110 560 Q1250 470 1400 560 Z" fill="#5a8a4a"/>
  <path d="M0 760 Q480 640 960 720 Q1440 790 1920 690 L1920 1080 L0 1080 Z" fill="#4f7f3f"/>
  <g fill="#3f6a32">{''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in [(80,760,60),(200,740,70),(1700,720,64),(1820,740,70),(560,700,50),(1500,760,56)])}</g>
  <g transform="translate(700 650)"><rect x="0" y="60" width="220" height="120" fill="#efe2c4" stroke="#b8a07a" stroke-width="4"/>
    <path d="M40 60 L110 -30 L180 60 Z" fill="#e8b04a" stroke="#b9802a" stroke-width="4"/><rect x="88" y="110" width="44" height="70" rx="20" fill="#7a4a2a"/>
    <path d="M110 -30 L110 -70" stroke="#d7263d" stroke-width="5"/><path d="M110 -70 L140 -60 L110 -50 Z" fill="#f08a24"/></g>
  <path d="M0 960 Q960 900 1920 960 L1920 1080 L0 1080 Z" fill="#8a6a42"/>''',
  grad("ah-sky", "#7fc0ee", "#fff0d0"))

# ---------- Ep11: night sky over the forest with the Saptarishi (Big Dipper) pointing to the bright Pole Star
dip = [(420, 420), (540, 440), (640, 480), (740, 520), (780, 640), (920, 660), (940, 540)]
pole = (1040, 270)
W("pole-star-sky", "A clear night sky over the forest: the seven Saptarishi stars (Big Dipper) and their two pointer stars leading to the bright Pole Star, Dhruva Tara.", f'''
  <rect width="1920" height="1080" fill="url(#ps-sky)"/>
  {stars(140, 11, 800, 0.7)}
  <path d="{' '.join(('M' if i == 0 else 'L') + f'{x} {y}' for i, (x, y) in enumerate(dip))} L740 520" stroke="#9fc4ff" stroke-width="3" fill="none" opacity="0.6"/>
  <g fill="#fff">{''.join(f'<circle cx="{x}" cy="{y}" r="9"/>' for x, y in dip)}</g>
  <path d="M940 540 L{pole[0]} {pole[1] + 30}" stroke="#ffe27a" stroke-width="3" stroke-dasharray="10 12" opacity="0.8"/>
  <circle cx="{pole[0]}" cy="{pole[1]}" r="60" fill="#fff3c0" opacity="0.25"/>
  <circle cx="{pole[0]}" cy="{pole[1]}" r="30" fill="#fff3c0" opacity="0.5"/>
  <path d="M{pole[0]} {pole[1] - 44} L{pole[0] + 8} {pole[1] - 8} L{pole[0] + 44} {pole[1]} L{pole[0] + 8} {pole[1] + 8} L{pole[0]} {pole[1] + 44} L{pole[0] - 8} {pole[1] + 8} L{pole[0] - 44} {pole[1]} L{pole[0] - 8} {pole[1] - 8} Z" fill="#fff"/>
  <path d="M0 860 Q300 760 600 830 Q960 740 1320 820 Q1640 760 1920 820 L1920 1080 L0 1080 Z" fill="#14281e"/>
  <g fill="#0f1f17">{''.join(f'<path d="M{x} 900 L{x + 60} {700 + (x * 7) % 90} L{x + 120} 900 Z"/>' for x in range(-40, 1920, 110))}</g>
  <rect y="960" width="1920" height="120" fill="#0c1912"/>''',
  grad("ps-sky", "#0b1440", "#26306a"))

# ---------- Ep12: a moonlit village path at night (the Moon itself is a character)
W("moonlit-path", "A quiet village path on a starry night after a festival feast: little houses with lamps, trees, an open sky for the Moon.", f'''
  <rect width="1920" height="1080" fill="url(#mp-sky)"/>
  {stars(90, 7, 520, 0.8)}
  <path d="M0 700 Q480 640 960 690 Q1440 740 1920 670 L1920 1080 L0 1080 Z" fill="#2f4a3a"/>
  {''.join(f'<g transform="translate({x} {y})"><rect x="0" y="0" width="160" height="110" fill="#c9a37a"/><path d="M-20 0 L80 -70 L180 0 Z" fill="#8a4a2a"/><rect x="60" y="50" width="40" height="60" fill="#5a3a20"/><circle cx="130" cy="40" r="10" fill="#ffd447"/></g>' for x, y in [(120, 620), (1580, 600), (1360, 640)])}
  <g fill="#1f3a2a"><circle cx="420" cy="620" r="90"/><circle cx="500" cy="600" r="70"/><rect x="440" y="640" width="24" height="90" fill="#4a3020"/></g>
  <path d="M700 1080 Q860 860 940 700 L1000 700 Q1080 860 1260 1080 Z" fill="#b89a6a"/>
  <g fill="#ffd447" opacity="0.9">{''.join(f'<circle cx="{x}" cy="{y}" r="7"/>' for x, y in [(680,900),(1300,920),(760,820),(1180,830)])}</g>''',
  grad("mp-sky", "#14204e", "#3a4a8a"))

# ---------- Ep12 real place: Siddhivinayak Temple, Mumbai (simple illustrated)
W("siddhivinayak", "Shree Siddhivinayak Temple, Prabhadevi, Mumbai (illustrated): a white temple with a big gold dome and small gold domes, city buildings behind.", f'''
  <rect width="1920" height="1080" fill="url(#sv-sky)"/>
  <g fill="#b7c3d0">{''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{1080 - y}"/>' for x, y, w in [(40,380,160),(240,300,140),(1500,320,160),(1700,260,180),(1380,420,110),(300,460,120)])}</g>
  <rect x="560" y="520" width="800" height="380" fill="#f5f0e6" stroke="#d9cfb8" stroke-width="6"/>
  <rect x="660" y="440" width="600" height="90" fill="#f0e8d8" stroke="#d9cfb8" stroke-width="5"/>
  <path d="M760 440 Q960 140 1160 440 Z" fill="url(#sv-gold)"/>
  <path d="M960 200 L960 120" stroke="#d79a1e" stroke-width="10"/><path d="M960 120 L1010 136 L960 152 Z" fill="#f08a24"/>
  {''.join(f'<path d="M{x - 50} 520 Q{x} 400 {x + 50} 520 Z" fill="url(#sv-gold)"/>' for x in (640, 1280))}
  {''.join(f'<rect x="{x}" y="620" width="70" height="120" rx="35" fill="#c9a36a" opacity="0.6"/>' for x in (630, 760, 1090, 1220))}
  <rect x="890" y="640" width="140" height="260" rx="70" fill="#7a4a2a"/>
  <rect y="900" width="1920" height="180" fill="#d8ccb4"/>
  <g fill="#f08a24">{''.join(f'<circle cx="{x}" cy="540" r="9"/>' for x in range(580, 1360, 40))}</g>''',
  grad("sv-sky", "#88c4f0", "#fdf1dc") + grad("sv-gold", "#ffe27a", "#d79a1e"))

# ---------- Ep13: inside a small Shiva temple sanctum (the Shivalinga is a prop)
W("temple-sanctum", "Inside a small, old stone Shiva temple: lamp-lit stone walls and pillars, a bell, flowers. Warm and calm.", f'''
  <rect width="1920" height="1080" fill="#5a4636"/>
  <path d="M480 0 L1440 0 L1440 880 L480 880 Z" fill="#7a6250"/>
  <path d="M600 880 L600 300 Q960 80 1320 300 L1320 880 Z" fill="#3a2c22"/>
  <ellipse cx="960" cy="860" rx="420" ry="120" fill="#ffd27a" opacity="0.18"/>
  {''.join(f'<rect x="{x}" y="80" width="110" height="800" fill="#8a7260"/><rect x="{x - 12}" y="60" width="134" height="40" fill="#6a5444"/>' for x in (280, 1530))}
  <path d="M960 0 L960 120" stroke="#b9802a" stroke-width="6"/><path d="M930 150 Q960 100 990 150 Z" fill="#d79a1e"/>
  {''.join(f'<g transform="translate({x} 780)"><path d="M0 0 Q30 -14 60 0 Q30 14 0 0 Z" fill="#d79a1e"/><path d="M30 -8 Q22 -40 30 -60 Q38 -40 30 -8 Z" fill="#ffb02e"/></g>' for x in (640, 1220))}
  <rect y="880" width="1920" height="200" fill="#4a3a2e"/>
  <g fill="#f08a24">{''.join(f'<circle cx="{x}" cy="300" r="10"/>' for x in range(620, 1310, 34))}</g>''')

# ---------- Ep13 real place: Thirukadaiyur temple with gopuram, Tamil Nadu
W("thirukadaiyur", "Amritaghateswarar-Abhirami Temple, Thirukadaiyur, Tamil Nadu (illustrated): a tall gopuram, temple walls with red and white stripes, a tank.", f'''
  <rect width="1920" height="1080" fill="url(#tk-sky)"/>
  <g fill="#fff" opacity="0.85"><ellipse cx="300" cy="140" rx="160" ry="30"/><ellipse cx="1600" cy="180" rx="140" ry="28"/></g>
  {gopuram(960, 760, 420, 560)}
  {gopuram(1500, 760, 220, 280, col="#e6c06a")}
  <rect x="0" y="700" width="1920" height="80" fill="#f5efe2"/>
  <g fill="#c0392b">{''.join(f'<rect x="0" y="{y}" width="1920" height="14"/>' for y in (712, 742))}</g>
  <rect x="890" y="660" width="140" height="120" rx="60" fill="#5a3a20"/>
  <rect y="780" width="1920" height="300" fill="#d8c8a0"/>
  <path d="M120 900 L620 900 L660 1040 L80 1040 Z" fill="#4fa0c0"/>
  <g fill="#6a8a3a">{''.join(f'<circle cx="{x}" cy="760" r="50"/>' for x in (100, 1820, 1720))}</g>''',
  grad("tk-sky", "#6fb4ea", "#fff2d6"))

# ---------- Ep14: Krishna's golden palace at Dwarka by the sea
W("dwarka-palace", "Krishna's golden palace at Dwarka by the sea: gold domes, white walls, flags, blue sea and boats.", f'''
  <rect width="1920" height="1080" fill="url(#dw-sky)"/>
  <rect y="600" width="1920" height="140" fill="#3a9ac8"/>
  <g stroke="#fff" stroke-width="4" opacity="0.6"><path d="M100 650 L200 650"/><path d="M1600 680 L1720 680"/><path d="M400 700 L480 700"/></g>
  <path d="M1650 640 L1760 640 L1740 670 L1670 670 Z" fill="#8a5a2a"/><path d="M1705 640 L1705 570 L1750 630 Z" fill="#fff"/>
  <rect x="380" y="380" width="1160" height="420" fill="#fbf6ea" stroke="#e0d2b0" stroke-width="6"/>
  {''.join(f'<path d="M{x - 90} 380 Q{x} {220 if x == 960 else 280} {x + 90} 380 Z" fill="url(#dw-gold)"/><path d="M{x} {230 if x == 960 else 290} L{x} {170 if x == 960 else 240}" stroke="#d79a1e" stroke-width="7"/><path d="M{x} {170 if x == 960 else 240} L{x + 40} {184 if x == 960 else 254} L{x} {198 if x == 960 else 268} Z" fill="#f08a24"/>' for x in (520, 960, 1400))}
  {''.join(f'<rect x="{x}" y="470" width="60" height="110" rx="30" fill="#e8c46a" opacity="0.7"/>' for x in range(450, 1480, 130))}
  <rect x="880" y="600" width="160" height="200" rx="80" fill="url(#dw-gold)"/>
  <rect y="800" width="1920" height="280" fill="#e8d9b4"/>
  <path d="M860 800 L1060 800 L1120 1080 L800 1080 Z" fill="#d9c08a"/>''',
  grad("dw-sky", "#8fd0f5", "#fff4dc") + grad("dw-gold", "#ffe27a", "#d79a1e"))

# ---------- Ep14: Sudama's small village hut
W("sudama-hut", "Sudama's tiny thatched hut in a poor village: mud walls, a broken fence, a dry tree, a cloudy morning.", f'''
  <rect width="1920" height="1080" fill="url(#sh-sky)"/>
  <path d="M0 720 Q960 680 1920 720 L1920 1080 L0 1080 Z" fill="#c9ad7a"/>
  <g transform="translate(700 470)"><rect x="0" y="80" width="460" height="260" fill="#b98a5a"/>
    <path d="M-60 90 L230 -80 L520 90 Z" fill="#a88a4a"/><g stroke="#8a6a32" stroke-width="5">{''.join(f'<path d="M{x} {-60 + abs(230 - x) * 0.7:.0f} L{x - 10} 90"/>' for x in range(0, 461, 40))}</g>
    <rect x="190" y="180" width="90" height="160" fill="#5a3a20"/><rect x="340" y="160" width="70" height="60" fill="#5a3a20"/></g>
  <g stroke="#8a6a42" stroke-width="10">{''.join(f'<path d="M{x} 860 L{x + (6 if x % 3 else -8)} 760"/>' for x in range(200, 640, 60))}<path d="M190 800 L640 790"/></g>
  <path d="M1500 900 L1520 560" stroke="#6a4a2a" stroke-width="26"/><g stroke="#6a4a2a" stroke-width="10"><path d="M1515 650 L1440 580"/><path d="M1518 610 L1600 540"/></g>''',
  grad("sh-sky", "#b8cfe0", "#f2e8d2"))

# ---------- Ep14 real place: Sudama Mandir, Porbandar
W("sudama-mandir", "Sudama Mandir in Porbandar, Gujarat (illustrated): a white stone temple with a shikhara and flag, a courtyard where pigeons gather.", f'''
  <rect width="1920" height="1080" fill="url(#sm-sky)"/>
  <rect x="660" y="520" width="600" height="320" fill="#f7f2e6" stroke="#d8ccb4" stroke-width="6"/>
  <path d="M820 520 Q960 160 1100 520 Z" fill="#efe6d2" stroke="#d8ccb4" stroke-width="6"/>
  <g stroke="#d8ccb4" stroke-width="4">{''.join(f'<path d="M{820 + i * 20} 520 Q960 {190 + i * 30} {1100 - i * 20} 520" fill="none"/>' for i in range(1, 6))}</g>
  <path d="M960 200 L960 110" stroke="#b9802a" stroke-width="8"/><path d="M960 110 L1030 128 L960 146 Z" fill="#f08a24"/>
  <rect x="900" y="660" width="120" height="180" rx="60" fill="#7a4a2a"/>
  {''.join(f'<rect x="{x}" y="600" width="60" height="100" rx="30" fill="#d8ccb4"/>' for x in (720, 800, 1060, 1140))}
  <rect y="840" width="1920" height="240" fill="#e6dcc6"/>
  <g fill="#8a8f9a">{''.join(f'<ellipse cx="{x}" cy="{y}" rx="16" ry="10"/><circle cx="{x + 12}" cy="{y - 8}" r="7"/>' for x, y in [(400,930),(460,960),(1450,940),(1520,920),(1380,980)])}</g>''',
  grad("sm-sky", "#86c6f0", "#fdf3de"))

# ================= props =================
P = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">\n  <!-- {c} -->\n{body}\n</svg>\n'
(C / "pillar.svg").write_text(P.format(vb="0 0 300 900", w=300, h=900, c="A tall carved stone pillar from the palace hall.", body='''
  <defs><linearGradient id="pl-s" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#b8a690"/><stop offset="100%" stop-color="#8a7a68"/></linearGradient></defs>
  <ellipse cx="150" cy="880" rx="130" ry="14" fill="#000" opacity="0.15"/>
  <rect x="20" y="0" width="260" height="60" fill="#8a7a68"/><rect x="60" y="60" width="180" height="760" fill="url(#pl-s)"/>
  <rect x="20" y="820" width="260" height="60" fill="#8a7a68"/>
  <g stroke="#6a5a4a" stroke-width="4" fill="none"><path d="M60 200 L240 200"/><path d="M60 620 L240 620"/><path d="M150 260 Q190 410 150 560 Q110 410 150 260 Z"/></g>'''))
(C / "pillar-cracked.svg").write_text(P.format(vb="0 0 300 900", w=300, h=900, c="The stone pillar cracking open with golden light bursting out.", body='''
  <defs><linearGradient id="pc-s" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#b8a690"/><stop offset="100%" stop-color="#8a7a68"/></linearGradient></defs>
  <ellipse cx="150" cy="880" rx="130" ry="14" fill="#000" opacity="0.15"/>
  <circle cx="150" cy="430" r="150" fill="#fff3c0" opacity="0.6"/>
  <rect x="20" y="0" width="260" height="60" fill="#8a7a68"/>
  <path d="M60 60 L240 60 L240 820 L60 820 Z" fill="url(#pc-s)"/>
  <path d="M150 60 L120 250 L175 380 L110 520 L165 640 L140 820" stroke="#fff3c0" stroke-width="26" fill="none" stroke-linejoin="round"/>
  <path d="M150 60 L120 250 L175 380 L110 520 L165 640 L140 820" stroke="#ffd447" stroke-width="10" fill="none" stroke-linejoin="round"/>
  <rect x="20" y="820" width="260" height="60" fill="#8a7a68"/>'''))
(C / "shivalinga.svg").write_text(P.format(vb="0 0 600 500", w=600, h=500, c="A Shivalinga on its base, with three lines of vibhuti, a flower garland and a lamp glow.", body='''
  <ellipse cx="300" cy="480" rx="260" ry="16" fill="#000" opacity="0.15"/>
  <path d="M60 330 Q60 290 300 290 Q540 290 540 330 L540 380 Q540 420 300 420 Q60 420 60 380 Z" fill="#4a4a52"/>
  <path d="M540 340 L600 350 L600 380 L540 380 Z" fill="#4a4a52"/>
  <rect x="120" y="420" width="360" height="50" fill="#3a3a42"/>
  <path d="M200 300 L200 140 Q200 40 300 40 Q400 40 400 140 L400 300 Z" fill="#2f2f36"/>
  <g stroke="#f5f0e6" stroke-width="10" stroke-linecap="round"><path d="M222 130 L378 130"/><path d="M220 155 L380 155"/><path d="M222 180 L378 180"/></g>
  <circle cx="300" cy="155" r="10" fill="#d7263d"/>
  <path d="M206 230 Q300 300 394 230" stroke="#f08a24" stroke-width="16" stroke-dasharray="3 14" stroke-linecap="round" fill="none"/>'''))
(C / "modak-plate.svg").write_text(P.format(vb="0 0 400 220", w=400, h=220, c="A plate piled high with sweet modaks.", body='''
  <ellipse cx="200" cy="190" rx="190" ry="26" fill="#d79a1e"/><ellipse cx="200" cy="180" rx="170" ry="20" fill="#ffe27a"/>
  ''' + "".join(f'<path d="M{x - 34} {y} Q{x - 30} {y - 50} {x} {y - 70} Q{x + 30} {y - 50} {x + 34} {y} Z" fill="#fff4dc" stroke="#e0c48a" stroke-width="4"/>' for x, y in [(120, 180), (200, 180), (280, 180), (160, 130), (240, 130), (200, 82)])))
(C / "snake.svg").write_text(P.format(vb="0 0 400 160", w=400, h=160, c="A small, friendly green snake crossing the path.", body='''
  <path d="M20 120 Q80 60 140 110 Q200 160 260 100 Q310 50 350 80" stroke="#3f9a4a" stroke-width="30" fill="none" stroke-linecap="round"/>
  <ellipse cx="365" cy="84" rx="30" ry="22" fill="#3f9a4a"/><circle cx="374" cy="76" r="5" fill="#fff"/><circle cx="375" cy="77" r="2.5" fill="#000"/>
  <path d="M394 90 l14 4 m-14 -4 l12 10" stroke="#d7263d" stroke-width="3"/>'''))
(C / "chandra.svg").write_text(P.format(vb="0 0 500 500", w=500, h=500, c="Chandra, the Moon: a glowing full moon with a friendly face (eyes/mouth variants so he can talk and laugh).", body='''
  <circle cx="250" cy="250" r="240" fill="#fffbe6" opacity="0.35"/>
  <circle cx="250" cy="250" r="190" fill="#fdf6d8"/>
  <g fill="#e8dfbe"><circle cx="170" cy="160" r="26"/><circle cx="340" cy="330" r="34"/><circle cx="330" cy="150" r="16"/><circle cx="150" cy="350" r="18"/></g>
  <path d="M170 200 Q195 188 220 198" stroke="#8a7a52" stroke-width="7" stroke-linecap="round" fill="none"/>
  <path d="M280 198 Q305 188 330 200" stroke="#8a7a52" stroke-width="7" stroke-linecap="round" fill="none"/>
  <g id="eyes-open"><ellipse cx="195" cy="235" rx="18" ry="20" fill="#fff"/><ellipse cx="305" cy="235" rx="18" ry="20" fill="#fff"/><circle cx="198" cy="238" r="11" fill="#3a3a5a"/><circle cx="308" cy="238" r="11" fill="#3a3a5a"/><circle cx="202" cy="232" r="4" fill="#fff"/><circle cx="312" cy="232" r="4" fill="#fff"/></g>
  <g id="eyes-closed"><path d="M177 238 Q195 250 213 238" stroke="#3a3a5a" stroke-width="7" stroke-linecap="round" fill="none"/><path d="M287 238 Q305 250 323 238" stroke="#3a3a5a" stroke-width="7" stroke-linecap="round" fill="none"/></g>
  <ellipse cx="160" cy="285" rx="20" ry="11" fill="#f2a3b5" opacity="0.5"/><ellipse cx="340" cy="285" rx="20" ry="11" fill="#f2a3b5" opacity="0.5"/>
  <g id="mouth-open"><path d="M205 300 Q250 360 295 300 Q250 318 205 300 Z" fill="#8a3a4a"/></g>
  <g id="mouth-closed"><path d="M212 305 Q250 330 288 305" stroke="#8a3a4a" stroke-width="8" stroke-linecap="round" fill="none"/></g>'''))
(C / "chandra-crescent.svg").write_text(P.format(vb="0 0 500 500", w=500, h=500, c="The Moon as a thin crescent: Ganesha's curse made him shrink and grow each month.", body='''
  <circle cx="250" cy="250" r="230" fill="#fffbe6" opacity="0.25"/>
  <path d="M300 60 A190 190 0 1 0 300 440 A150 190 0 1 1 300 60 Z" fill="#fdf6d8"/>'''))
(C / "rice-bundle.svg").write_text(P.format(vb="0 0 300 260", w=300, h=260, c="Sudama's gift: a small cloth bundle of poha (flattened rice), some spilling out.", body='''
  <path d="M40 120 Q150 60 260 120 Q290 220 150 240 Q10 220 40 120 Z" fill="#c7b08a" stroke="#8a6a40" stroke-width="6"/>
  <path d="M110 90 Q150 30 190 90" stroke="#8a6a40" stroke-width="10" fill="none"/>
  <g fill="#fff8e6">''' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5" transform="rotate({x % 60} {x} {y})"/>' for x, y in [(90, 130), (120, 120), (150, 118), (180, 122), (210, 132), (135, 140), (165, 142)]) + '</g>'))
