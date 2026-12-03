"""Pick a background track from assets/music, only if its licence is recorded.

LICENSES.md format, one track per line:
  | file.mp3 | Track title | Artist | https://source/url | Licence name |
"""
from __future__ import annotations

import hashlib
from pathlib import Path

AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}


def read_licenses(folder: Path) -> dict[str, dict]:
    f = folder / "LICENSES.md"
    out = {}
    if not f.exists():
        return out
    for line in f.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and Path(cells[0]).suffix.lower() in AUDIO:
            out[cells[0]] = {"title": cells[1], "artist": cells[2], "source": cells[3], "license": cells[4]}
    return out


def pick_track(folder: Path, script_id: str, mood: str = "", pin: str | None = None) -> tuple[dict | None, list[str]]:
    warnings = []
    tracks = sorted(p for p in folder.glob("*") if p.suffix.lower() in AUDIO)
    if not tracks:
        return None, [f"No music in {folder}: add royalty-free tracks and list them in LICENSES.md"]
    lic = read_licenses(folder)
    licensed = [p for p in tracks if p.name in lic]
    unlicensed = [p.name for p in tracks if p.name not in lic]
    if unlicensed:
        warnings.append(f"Skipping tracks with no LICENSES.md entry: {', '.join(unlicensed)}")
    if not licensed:
        return None, warnings + ["No licensed tracks available"]
    if pin:
        hit = next((p for p in licensed if p.name == pin), None)
        if hit:
            return {"path": str(hit), "file": hit.name, **lic[hit.name]}, warnings
        warnings.append(f"Pinned track '{pin}' is missing or not in LICENSES.md; picking another")
    # Prefer tracks whose name/title matches a mood word, then pick deterministically per video.
    words = {w for w in mood.lower().replace(",", " ").split() if len(w) > 3}
    mood_hits = [p for p in licensed if words & set((p.stem + " " + lic[p.name]["title"]).lower().replace("-", " ").split())]
    pool = mood_hits or licensed
    idx = int(hashlib.sha1(script_id.encode()).hexdigest(), 16) % len(pool)
    p = pool[idx]
    return {"path": str(p), "file": p.name, **lic[p.name]}, warnings
