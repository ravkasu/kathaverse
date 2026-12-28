"""HTML templates for the channel site (plain strings, no template engine)."""
from __future__ import annotations

import html
import json

SPEAKERS = {"kavi": "Kavi", "ganesha": "Ganesha", "murugan": "Murugan", "shiva": "Shiva",
            "parvati": "Parvati", "narada": "Narada", "narrator": "Narrator"}


def e(s) -> str:
    return html.escape(str(s or ""))


def url(up: str, path: str | None) -> str:
    """Relative paths get the ../ prefix; full URLs (YouTube thumbnails) stay as they are."""
    return "" if not path else path if path.startswith("http") else up + path


def mmss(sec) -> str:
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


def when(v: dict) -> str:
    if v.get("publish_at"):
        return f"Premieres {v['publish_at'][:10]}" if v.get("stage") == "approved" else f"Published {v['publish_at'][:10]}"
    return "Coming soon on YouTube"


def episode_buttons(site: dict, up: str, current: str | None) -> str:
    """One see-through button per episode (Episode 1, Episode 2, ...), current one highlighted."""
    return "".join(
        f'<a class="ep-btn{" on" if ep["id"] == current else ""}" href="{up}watch/{e(ep["id"])}.html"'
        f' title="{e(ep["title"])}">Episode {e(ep["number"])}</a>'
        for ep in site.get("episodes", []))


def head(site: dict, title: str, desc: str, depth: int, image: str | None = None,
         current: str | None = None) -> str:
    up = "../" * depth
    og = f'<meta property="og:image" content="{up}{e(image)}">' if image else ""
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc[:160])}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:200])}">{og}
<link rel="icon" href="{up}assets/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;800&family=Nunito:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">
</head><body>
<header class="top"><a class="brand" href="{up}index.html"><img src="{up}assets/logo.png" alt=""><span>{e(site['name'])}</span></a>
<nav><a href="{up}index.html#episodes">Episodes</a><a href="{up}index.html#shorts">Shorts</a><a href="{up}index.html#about">About</a>
{f'<a href="{up}privacy.html">Privacy</a><a href="{up}terms.html">Terms</a>' if site.get('public') else ''}
{f'<a class="yt" href="{e(site["youtube"])}" target="_blank" rel="noopener">YouTube</a>' if site.get('youtube') else ''}</nav>
<div class="eps">{episode_buttons(site, up, current)}</div></header>
"""


SISTER_CHANNELS = """<p>Our other channels: <a href="https://www.youtube.com/@ItsCrazyWorldTour" target="_blank" rel="noopener">🌍 Travel</a> · <a href="https://www.youtube.com/@VISTROch" target="_blank" rel="noopener">🙏 Bhakti</a></p>"""


def foot(site: dict, depth: int) -> str:
    up = "../" * depth
    return f"""<footer><p>© {e(site['name'])} · Animated stories of gods, temples &amp; legends</p>
<p class="muted">Retellings of traditional stories; versions differ across regions. Updated {e(site['built'])}.</p>
{f'<p class="muted"><a href="{up}privacy.html">Privacy Policy</a> · <a href="{up}terms.html">Terms of Service</a> · Videos play through YouTube (<a href="https://www.youtube.com/t/terms" target="_blank" rel="noopener">YouTube Terms</a>, <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google Privacy Policy</a>)</p>' if site.get('public') else ''}
{SISTER_CHANNELS if site.get('key') == 'kathaverse' else ''}</footer>
<script src="{up}assets/site.js"></script></body></html>"""


def card(v: dict, depth: int = 0) -> str:
    up = "../" * depth
    short = v["format"] == "short"
    poster = f'<img loading="lazy" src="{e(url(up, v["poster"]))}" alt="">' if v.get("poster") else ""
    return f"""<a class="card{' short' if short else ''}" href="{up}watch/{e(v['id'])}.html">
<div class="thumb">{poster}<span class="dur">{mmss(v.get('duration'))}</span></div>
<h3>{e(v['title'])}</h3><p class="muted">{e(when(v))}</p></a>"""


def index(site: dict, videos: list[dict]) -> str:
    eps = [v for v in videos if v["format"] == "long"]
    shorts = [v for v in videos if v["format"] == "short"]
    latest = eps[0] if eps else None
    hero = ""
    if latest:
        hero = f"""<section class="hero" style="background-image:linear-gradient(90deg,rgba(11,13,46,.95) 30%,rgba(11,13,46,.2)),url('{e(latest.get('poster'))}')">
<div><p class="kicker">New episode</p><h1>{e(latest['title'])}</h1>
<p>{e(latest['about'].split(chr(10))[0])}</p>
<a class="btn" href="watch/{e(latest['id'])}.html">▶ Watch now</a></div></section>"""
    return head(site, f"{site['name']}: animated stories of gods, temples & legends",
                "Animated stories from Indian mythology, temples and timeless legends, told by Kavi, a curious little explorer.",
                0, latest.get("poster") if latest else None) + f"""
<main>
{hero}
<section id="episodes"><h2>Episodes</h2><div class="grid">{''.join(card(v) for v in eps) or '<p class="muted">First episode coming soon.</p>'}</div></section>
<section id="shorts"><h2>Shorts</h2><div class="row">{''.join(card(v) for v in shorts) or '<p class="muted">No Shorts yet.</p>'}</div></section>
<section id="about" class="about"><img src="assets/logo.png" alt="">
<div><h2>About {e(site['name'])}</h2>
<p>Every week, Kavi lights his grandmother's magic diya and steps inside a real story from Indian mythology: gods, sages, brave kids and the temples where these legends still live today.</p>
<p>Each episode ends with a simple lesson for the whole family and a visit to a real place you can go and see.</p>
{f'<a class="btn" href="{e(site["youtube"])}" target="_blank" rel="noopener">Subscribe on YouTube</a>' if site.get('youtube') else ''}</div></section>
</main>""" + foot(site, 0)


def story_html(v: dict) -> str:
    if not v.get("story"):
        return ""
    parts = ['<section class="story"><h2>The story</h2>']
    for sec in v["story"]:
        if sec["heading"]:
            t = f' <button class="seek" data-t="{int(sec["t"] or 0)}">{mmss(sec["t"])}</button>' if sec.get("t") is not None else ""
            parts.append(f"<h3>{e(sec['heading'])}{t}</h3>")
        for b in sec["blocks"]:
            if b["kind"] == "narration":
                parts.append(f"<p>{e(b['text'])}</p>")
            else:
                who = SPEAKERS.get(b["speaker"], b["speaker"].title())
                parts.append(f'<blockquote class="say {e(b["speaker"])}"><b>{e(who)}</b>{e(b["text"])}</blockquote>')
    moral = v["script"].get("moral")
    if moral:
        parts.append(f'<div class="moral"><b>Today\'s lesson</b><p>{e(moral)}</p></div>')
    parts.append("</section>")
    return "".join(parts)


def sources_html(v: dict) -> str:
    src = v["script"].get("sources") or []
    if not src:
        return ""
    items = "".join(f'<li>{e(s["claim"])}: <a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["url"])}</a></li>'
                    for s in src)
    return f'<section class="sources"><h2>Sources</h2><ul>{items}</ul></section>'


def watch(site: dict, v: dict, videos: list[dict]) -> str:
    short = v["format"] == "short"
    related = [x for x in videos if x["id"] != v["id"] and x["episode_id"] == v["episode_id"]]
    others = [x for x in videos if x["id"] != v["id"] and x not in related]
    chap = ""
    if v["chapters"]:
        chap = '<div class="chapters">' + "".join(
            f'<button class="seek" data-t="{c["t"]}"><span>{mmss(c["t"])}</span>{e(c["title"])}</button>'
            for c in v["chapters"]) + "</div>"
    yt = f'<a class="btn ghost" href="{e(v["youtube"])}" target="_blank" rel="noopener">Watch on YouTube</a>' if v.get("youtube") else ""
    tags = " ".join(f'<span class="tag">{e(t)}</span>' for t in v["hashtags"])
    ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"],
          "description": v["about"][:300], "thumbnailUrl": v.get("poster"), "contentUrl": v["src"],
          "duration": f"PT{int(v.get('duration') or 0)}S"}
    poster = f' poster="{e(url("../", v["poster"]))}"' if v.get("poster") else ""
    if v.get("embed"):
        player = (f'<iframe id="ytplayer" data-src="{e(v["embed"])}" src="{e(v["embed"])}?rel=0" title="{e(v["title"])}" '
                  'allow="accelerometer; autoplay; encrypted-media; picture-in-picture; web-share" allowfullscreen></iframe>')
    else:
        player = f'<video id="player" controls playsinline preload="metadata"{poster} src="../{e(v["src"])}"></video>'
    return head(site, f"{v['title']} | {site['name']}", v["about"], 1, v.get("poster"),
                current=v["episode_id"]) + f"""
<main class="watch{' is-short' if short else ''}">
<div class="primary">
<div class="player">{player}</div>
<h1>{e(v['title'])}</h1>
<p class="meta">{e(when(v))} · {mmss(v.get('duration'))}</p>
<div class="actions">{yt}<button class="btn ghost" id="share">Copy link</button></div>
{chap}
<details class="desc" {'open' if short else ''}><summary>Description</summary><p>{e(v['about']).replace(chr(10), '<br>')}</p><p>{tags}</p></details>
{story_html(v)}
{sources_html(v)}
</div>
<aside><h2>{'From this episode' if related else 'More stories'}</h2>
{''.join(card(x, 1) for x in (related + others)[:12])}</aside>
</main>
<script type="application/ld+json">{json.dumps(ld)}</script>""" + foot(site, 1)


CSS = """
:root{--bg:#0b0d2e;--panel:#161a4a;--panel2:#1f2462;--ink:#fdf3e3;--muted:#b9b4dd;--gold:#ffd34d;--saffron:#ff8c1a;--red:#d7263d;--radius:16px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Nunito,system-ui,-apple-system,sans-serif}
a{color:var(--gold)}h1,h2,h3{font-family:'Baloo 2',system-ui,sans-serif;line-height:1.2}
.muted{color:var(--muted)}
.top{position:sticky;top:0;z-index:10;display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding:10px 16px;background:rgba(11,13,46,.92);backdrop-filter:blur(8px);border-bottom:1px solid #262b6e;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font:800 22px 'Baloo 2',sans-serif}
.brand img{width:40px;height:40px;border-radius:50%}
nav{display:flex;gap:16px;flex-wrap:wrap}nav a{color:var(--muted);text-decoration:none;font-weight:700}nav a:hover{color:var(--gold)}
nav a.yt{color:#fff;background:var(--red);padding:2px 12px;border-radius:99px}
.eps{flex-basis:100%;display:flex;gap:8px;overflow-x:auto;padding:2px 0 4px;scrollbar-width:none}
.eps::-webkit-scrollbar{display:none}
.ep-btn{flex:0 0 auto;padding:5px 16px;border-radius:99px;border:1px solid rgba(255,211,77,.55);background:transparent;
  color:var(--ink);text-decoration:none;font-weight:700;font-size:14px;transition:background .2s,border-color .2s}
.ep-btn:hover{background:rgba(255,211,77,.12);border-color:var(--gold)}
.ep-btn.on{background:rgba(255,211,77,.18);border-color:var(--gold);color:var(--gold)}
main{max-width:1240px;margin:auto;padding:16px}
.hero{border-radius:var(--radius);min-height:380px;display:flex;align-items:center;padding:32px;background-size:cover;background-position:center right;margin-bottom:24px}
.hero div{max-width:560px}.hero h1{font-size:clamp(28px,4vw,46px);margin:.2em 0}
.kicker{color:var(--saffron);font-weight:800;text-transform:uppercase;letter-spacing:.08em;margin:0}
.btn{display:inline-block;background:var(--gold);color:#1a1240;border:0;border-radius:99px;padding:10px 22px;font:800 16px Nunito,sans-serif;text-decoration:none;cursor:pointer}
.btn.ghost{background:var(--panel2);color:var(--ink)}
section h2{font-size:28px;margin:28px 0 12px}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.row{display:flex;gap:16px;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x mandatory}
.card{display:block;text-decoration:none;color:var(--ink);scroll-snap-align:start}
.card .thumb{position:relative;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:var(--panel)}
.card.short{flex:0 0 200px}.card.short .thumb{aspect-ratio:9/16}
.card img{width:100%;height:100%;object-fit:cover;transition:transform .3s}.card:hover img{transform:scale(1.04)}
.dur{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.75);padding:0 6px;border-radius:6px;font-size:13px}
.card h3{font-size:17px;margin:8px 0 2px}.card p{margin:0;font-size:14px}
.about{display:flex;gap:24px;align-items:center;background:var(--panel);border-radius:var(--radius);padding:24px;margin-top:32px}
.about img{width:140px;height:140px;border-radius:50%}
.watch{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px}
.player video,.player iframe{width:100%;border-radius:var(--radius);background:#000;display:block;border:0;aspect-ratio:16/9}
.is-short .player{max-width:420px;margin:auto}.is-short .player video,.is-short .player iframe{aspect-ratio:9/16}
.watch h1{font-size:clamp(22px,3vw,32px);margin:14px 0 4px}.meta{color:var(--muted);margin:0 0 10px}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}
.chapters{display:flex;gap:8px;overflow-x:auto;padding:6px 0 12px}
.seek{background:var(--panel2);color:var(--ink);border:0;border-radius:10px;padding:8px 12px;font:700 14px Nunito,sans-serif;cursor:pointer;white-space:nowrap}
.seek span{color:var(--gold);margin-right:6px}.seek:hover{background:#2b3180}
h3 .seek{font-size:12px;padding:2px 8px;vertical-align:middle;margin-left:8px}
.desc{background:var(--panel);border-radius:12px;padding:12px 16px}.desc summary{cursor:pointer;font-weight:800}
.tag{color:#8fb4ff;margin-right:6px;font-size:14px}
.story{background:var(--panel);border-radius:var(--radius);padding:8px 24px 24px;margin-top:20px}
.story h3{color:var(--gold);font-size:22px;margin:22px 0 6px}
.say{margin:10px 0;padding:10px 14px;border-left:4px solid var(--saffron);background:var(--panel2);border-radius:0 10px 10px 0}
.say b{display:block;color:var(--saffron);font-size:14px;text-transform:uppercase;letter-spacing:.05em}
.say.ganesha{border-color:#ffb347}.say.ganesha b{color:#ffb347}.say.murugan{border-color:#ff6b6b}.say.murugan b{color:#ff6b6b}
.say.shiva{border-color:#7aa9e0}.say.shiva b{color:#7aa9e0}.say.kavi{border-color:var(--gold)}.say.kavi b{color:var(--gold)}
.moral{margin-top:22px;background:linear-gradient(135deg,#ff8c1a33,#ffd34d22);border:1px solid #ffd34d66;border-radius:12px;padding:14px 18px}
.moral b{color:var(--gold)}.moral p{margin:4px 0 0;font-size:19px}
.sources{font-size:14px;color:var(--muted)}.sources a{word-break:break-all}
aside h2{font-size:20px;margin-top:0}aside .card{display:grid;grid-template-columns:150px 1fr;gap:10px;margin-bottom:12px}
aside .card.short{grid-template-columns:84px 1fr}aside .card h3{font-size:15px;margin:0}
footer{max-width:1240px;margin:40px auto 0;padding:24px 16px;border-top:1px solid #262b6e;font-size:14px}
@media (max-width:900px){.watch{grid-template-columns:1fr}.about{flex-direction:column;text-align:center}.hero{padding:20px;min-height:300px}}
"""

JS = """
const v=document.getElementById('player'), yt=document.getElementById('ytplayer');
document.querySelectorAll('.seek').forEach(b=>b.addEventListener('click',()=>{
  if(v){v.currentTime=+b.dataset.t; v.play();}
  else if(yt){yt.src=yt.dataset.src+'?rel=0&autoplay=1&start='+(+b.dataset.t);}
  window.scrollTo({top:0,behavior:'smooth'});}));
const s=document.getElementById('share');
if(s)s.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);s.textContent='Copied!'}catch(e){s.textContent=location.href}});
"""
