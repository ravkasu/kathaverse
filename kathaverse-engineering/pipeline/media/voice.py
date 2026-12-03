"""Narration with edge-tts (free Microsoft Edge voices, no key).

edge-tts uses an unofficial endpoint: no SLA, may change or rate-limit. Swap this module
for any other TTS that writes an audio file per section.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


async def _say(text: str, voice: str, rate: str, path: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(path))


def synthesize(sections, voice_name: str, rate: str, out_dir: Path, say=None, probe=probe_duration) -> list[dict]:
    """One audio file per narrated section. Returns [{section, path, duration}]."""
    out_dir.mkdir(parents=True, exist_ok=True)
    say = say or (lambda text, path: asyncio.run(_say(text, voice_name, rate, path)))
    results = []
    for sec in sections:
        text = sec.get("narration", "").strip()
        if not text:
            continue
        path = out_dir / f"{sec['id']}.mp3"
        say(text, path)
        dur = probe(path)
        results.append({"section": sec["id"], "path": str(path), "duration": round(dur, 2)})
    return results
