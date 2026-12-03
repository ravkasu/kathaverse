"""Captions from narration audio with local Whisper (faster-whisper, CPU, free).

First use downloads the model once (~75 MB tiny, ~460 MB small) into ~/.cache/huggingface.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

SAMPLE_RATE = 16000


def load_audio(path: Path):
    """Decode any audio file to 16 kHz mono float32 with the ffmpeg CLI.

    faster-whisper's own decoder depends on a specific PyAV version that breaks with new
    FFmpeg builds; the CLI is stable, so we decode here and pass raw samples.
    """
    import numpy as np
    out = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-f", "s16le",
                          "-ac", "1", "-ar", str(SAMPLE_RATE), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768.0


def transcribe_words(audio: Path, model_size="small", model=None, loader=load_audio) -> list[dict]:
    """[{word, start, end}] with word-level timestamps."""
    if model is None:
        from faster_whisper import WhisperModel
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(loader(audio), word_timestamps=True, vad_filter=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            # Whisper marks a new word with a leading space; pieces without one ("3" + ",583")
            # belong to the previous word.
            if words and w.word and not w.word[0].isspace():
                words[-1]["word"] += w.word
                words[-1]["end"] = round(w.end, 2)
            else:
                words.append({"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    return words


def _norm(w: str) -> str:
    return "".join(ch for ch in w.lower() if ch.isalnum())


def align_to_text(words: list[dict], text: str) -> list[dict]:
    """Replace Whisper's spelling with the script's words, keeping Whisper's timings.

    We know exactly what was said (the narration), so only timing comes from Whisper.
    Where the word sequences line up 1:1 (equal or replaced spans of equal length), the
    script word wins; anything that doesn't line up keeps Whisper's text.
    """
    from difflib import SequenceMatcher
    script = text.split()
    out = [dict(w) for w in words]
    sm = SequenceMatcher(None, [_norm(w["word"]) for w in words], [_norm(s) for s in script], autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("equal", "replace") and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                out[i1 + k]["word"] = script[j1 + k]
    return out


def chunk_words(words: list[dict], max_words=4, max_seconds=1.8) -> list[dict]:
    """Group words into short caption cards (Shorts style: a few words at a time)."""
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w["end"] - cur[0]["start"] > max_seconds):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return [{"text": " ".join(x["word"] for x in c), "start": c[0]["start"], "end": c[-1]["end"]} for c in chunks]


def _ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(chunks: list[dict]) -> str:
    return "\n".join(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(chunks, 1))


def offset(chunks: list[dict], seconds: float) -> list[dict]:
    return [{**c, "start": round(c["start"] + seconds, 2), "end": round(c["end"] + seconds, 2)} for c in chunks]
