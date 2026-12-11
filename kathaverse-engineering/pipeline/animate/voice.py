"""Character voices with edge-tts (free, no key; unofficial endpoint, may rate-limit), plus
a loudness envelope per line that drives lip-flap."""
from __future__ import annotations

import asyncio
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np


def probe_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
                          str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


async def _say(text: str, cfg: dict, path: Path) -> None:
    import os
    import edge_tts
    # Cloud sandboxes reach the voice service only through an HTTPS proxy; aiohttp ignores
    # HTTPS_PROXY unless it is passed in. On a Mac without a proxy this is None.
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    await edge_tts.Communicate(text, cfg["voice"], rate=cfg.get("rate", "+0%"),
                               pitch=cfg.get("pitch", "+0Hz"), proxy=proxy).save(str(path))


def line_path(out_dir: Path, scene_id: str, i: int, text: str, cfg: dict) -> Path:
    h = hashlib.sha1(json.dumps([text, cfg], sort_keys=True).encode()).hexdigest()[:10]
    return out_dir / f"{scene_id}-{i:02d}-{h}.mp3"


def synthesize(jobs: list[dict], voices: dict, out_dir: Path, say=None, probe=probe_duration) -> dict:
    """jobs: [{scene, index, speaker, text}]. Returns {(scene, index): {path, duration}}.
    Files are cached by text+voice, so re-renders only make new or changed lines."""
    out_dir.mkdir(parents=True, exist_ok=True)
    say = say or (lambda text, cfg, path: asyncio.run(_say(text, cfg, path)))
    result = {}
    for j in jobs:
        cfg = voices.get(j["speaker"]) or voices["narrator"]
        path = line_path(out_dir, j["scene"], j["index"], j["text"], cfg)
        if not path.exists() or path.stat().st_size == 0:
            for attempt in range(3):
                try:
                    say(j["text"], cfg, path)
                    break
                except Exception:
                    if attempt == 2:
                        raise
        result[(j["scene"], j["index"])] = {"path": str(path), "duration": round(probe(path), 3)}
    return result


def envelope(path: str, fps: int) -> list[float]:
    """Loudness per video frame, normalised to 0..1."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return normalise_rms(np.frombuffer(raw, dtype=np.int16).astype(np.float32), 16000 // fps)


def normalise_rms(samples: np.ndarray, hop: int) -> list[float]:
    n = len(samples) // hop
    if n == 0:
        return []
    rms = np.sqrt(np.mean(samples[: n * hop].reshape(n, hop) ** 2, axis=1))
    peak = float(rms.max()) or 1.0
    return [round(float(v) / peak, 3) for v in rms]
