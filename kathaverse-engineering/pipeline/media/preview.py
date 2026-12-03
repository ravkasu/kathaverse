"""Contact sheet: one labelled frame per section, for the human reviewer."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

TILE = (360, 640)


def _frame(path: Path, kind: str, tmp: Path) -> Image.Image:
    if kind == "photo":
        return Image.open(path)
    out = tmp / (path.stem + ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(path), "-frames:v", "1", str(out)], check=True)
    return Image.open(out)


def contact_sheet(manifest: dict, out: Path, cols: int = 4) -> Path:
    secs = [s for s in manifest["sections"] if s["clip"] and s["clip"].get("path")]
    rows = max(1, -(-len(secs) // cols))
    sheet = Image.new("RGB", (cols * (TILE[0] + 10) + 10, rows * (TILE[1] + 10) + 10), (30, 30, 30))
    big, small = ImageFont.load_default(size=26), ImageFont.load_default(size=18)
    with tempfile.TemporaryDirectory() as td:
        for i, s in enumerate(secs):
            c = s["clip"]
            im = ImageOps.fit(ImageOps.exif_transpose(_frame(Path(c["path"]), c["kind"], Path(td))).convert("RGB"), TILE)
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, TILE[0], 74], fill=(0, 0, 0))
            d.text((10, 6), s["id"].upper(), fill="white", font=big)
            d.text((10, 42), f"{c['provider']} · {c['match']}", fill=(255, 210, 80), font=small)
            sheet.paste(im, (10 + (i % cols) * (TILE[0] + 10), 10 + (i // cols) * (TILE[1] + 10)))
    sheet.save(out, quality=88)
    return out


def html_preview(manifest: dict, script: dict, out: Path) -> Path:
    """A local page with every clip playing and every photo, next to its on-screen text."""
    import html as H
    import os
    texts = {s["id"]: s for s in script["sections"]}
    cards = []
    for s in manifest["sections"]:
        c, sec = s["clip"], texts[s["id"]]
        if not c or not c.get("path"):
            media = "<div class='missing'>No visual</div>"
        else:
            rel = os.path.relpath(c["path"], out.parent)
            media = (f"<img src='{H.escape(rel)}'>" if c["kind"] == "photo"
                     else f"<video src='{H.escape(rel)}' autoplay muted loop playsinline></video>")
        badge = {"real-photo": "real", "specific": "real"}.get(c["match"] if c else "", "representative")
        lines = "".join(f"<li>{H.escape(t)}</li>" for t in sec["on_screen_text"])
        src = (f"<a href='{H.escape(c['page_url'])}' target='_blank'>{H.escape(c['provider'])} · "
               f"{H.escape(c['author'] or '')} · {H.escape(c['license'])}</a>") if c else ""
        cards.append(f"<figure><div class='frame'>{media}<span class='b {badge}'>{badge}</span></div>"
                     f"<figcaption><b>{H.escape(sec.get('heading', s['id']))}</b> · {s['duration']}s"
                     f"<ul>{lines}</ul><small>{src}</small></figcaption></figure>")
    warn = "".join(f"<li>{H.escape(w)}</li>" for w in manifest["warnings"])
    page = f"""<!doctype html><meta charset=utf-8><title>Review: {H.escape(script['title'])}</title>
<style>
body{{font:15px system-ui;background:#111;color:#eee;margin:24px}} h1{{font-size:20px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}}
figure{{margin:0;background:#1c1c1c;border-radius:10px;overflow:hidden}}
.frame{{position:relative;aspect-ratio:9/16;background:#000}}
.frame video,.frame img{{width:100%;height:100%;object-fit:cover}}
.b{{position:absolute;top:8px;left:8px;padding:2px 8px;border-radius:99px;font-size:12px;font-weight:600}}
.real{{background:#2e7d32}} .representative{{background:#8d6e00}}
figcaption{{padding:10px 12px}} ul{{padding-left:18px;margin:6px 0}} small a{{color:#9ab}}
.missing{{display:grid;place-items:center;height:100%;color:#f66}} .warn{{color:#fc6}}
</style>
<h1>{H.escape(script['title'])}</h1>
<p>Frames are cropped to 9:16 as they will appear in the Short. Click a source link to see the original.</p>
<div class=grid>{''.join(cards)}</div>
<h2>Warnings</h2><ul class=warn>{warn or '<li>None</li>'}</ul>"""
    out.write_text(page)
    return out
