"""review/<id>/index.html: watch the video and read exactly what will be uploaded."""
from __future__ import annotations

import html
import json
from pathlib import Path


def _e(s) -> str:
    return html.escape(str(s))


def build(folder: Path) -> Path:
    meta = json.loads((folder / "metadata.json").read_text())
    script = json.loads((folder / "script.json").read_text())
    rec = json.loads((folder / "review.json").read_text())
    short = meta["format"] == "short"
    sid = meta["script_id"]
    checklist = [
        "Watched the whole video with sound",
        "Every fact on screen is correct (see Sources)",
        "No visual claims to show a place it doesn't",
        "Title and description are accurate, not clickbait",
        "Music is licensed (or none)",
        f"AI disclosure is right: currently {'ON' if meta['contains_synthetic_media'] else 'OFF'}",
    ]
    sources = "".join(f"<li>{_e(s['claim'])}: <a href='{_e(s['url'])}' target=_blank>{_e(s['url'])}</a></li>"
                      for s in script.get("sources", []))
    notes = "".join(f"<li>{_e(n)}</li>" for n in script.get("notes_for_reviewer", []))
    warns = "".join(f"<li>{_e(w)}</li>" for w in meta.get("warnings", []))
    thumb = "<img class=thumb src='thumbnail.jpg'>" if (folder / "thumbnail.jpg").exists() else ""
    thumb_note = ("Shorts can't get a custom thumbnail through the API; this cover is for your review only."
                  if short else "This thumbnail will be uploaded.")
    music = meta.get("music")
    page = f"""<!doctype html><meta charset=utf-8><title>Review: {_e(meta['title'])}</title>
<style>
body{{font:15px/1.5 system-ui;background:#0f0f0f;color:#eee;margin:0}}
main{{display:grid;grid-template-columns:{'420px' if short else '760px'} 1fr;gap:28px;padding:28px;max-width:1400px}}
video{{width:100%;border-radius:12px;background:#000}} .thumb{{width:100%;border-radius:8px;margin-top:10px}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:14px;text-transform:uppercase;letter-spacing:.06em;color:#9aa;margin:22px 0 6px}}
pre{{white-space:pre-wrap;background:#1a1a1a;padding:12px;border-radius:8px;font:13px/1.5 ui-monospace,monospace}}
.tag{{display:inline-block;background:#262626;border-radius:99px;padding:2px 10px;margin:2px;font-size:13px}}
.pill{{display:inline-block;padding:2px 10px;border-radius:99px;font-weight:600;font-size:12px}}
.on{{background:#8d6e00}} .off{{background:#2e7d32}} a{{color:#8ab4f8}} li{{margin:3px 0}}
.box{{background:#1a1a1a;border-radius:10px;padding:14px 16px;margin-top:10px}}
code{{background:#262626;padding:1px 6px;border-radius:4px}}
.warn li{{color:#fc6}}
</style>
<main>
<section>
  <video src="video.mp4" controls autoplay playsinline></video>
  {thumb}<p style="color:#999;font-size:13px">{thumb_note}</p>
</section>
<section>
  <h1>{_e(meta['title'])}</h1>
  <div>{_e(meta['format'])} · {meta['resolution'][0]}×{meta['resolution'][1]} · {meta['duration']}s ·
    AI disclosure <span class="pill {'on' if meta['contains_synthetic_media'] else 'off'}">{'ON' if meta['contains_synthetic_media'] else 'OFF'}</span> ·
    music: {_e(music['title'] + ' by ' + music['artist']) if music else '<b style=color:#fc6>none (silent)</b>'}</div>
  <h2>Description</h2><pre>{_e(meta['description'])}</pre>
  <h2>Tags</h2><div>{''.join(f"<span class=tag>{_e(t)}</span>" for t in meta['tags'])}</div>
  <h2>Sources for facts</h2><ul>{sources or '<li>none listed</li>'}</ul>
  <h2>Notes for you</h2><ul>{notes or '<li>none</li>'}</ul>
  <h2>Pipeline warnings</h2><ul class=warn>{warns or '<li style=color:#8c8>none</li>'}</ul>
  <h2>Before approving, check</h2><ul>{''.join(f'<li>☐ {_e(c)}</li>' for c in checklist)}</ul>
  <div class=box>
    <b>Approve:</b> move this folder <code>review/{_e(sid)}</code> into <code>approved/</code> (drag in Finder), or run
    <code>python -m pipeline.review approve {_e(sid)}</code><br>
    <b>Reject / ask for changes:</b> tell Claude what to change, or run
    <code>python -m pipeline.review reject {_e(sid)} "reason"</code><br>
    <span style="color:#999;font-size:13px">Submitted {_e(rec['submitted_at'])} · video fingerprint {_e(rec['video_sha256'][:12])}…:
    if the file changes after review, upload is blocked.</span>
  </div>
</section>
</main>"""
    out = folder / "index.html"
    out.write_text(page)
    return out
