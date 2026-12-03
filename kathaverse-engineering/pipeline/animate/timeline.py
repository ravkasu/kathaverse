"""Scene timing: who speaks when, and how long each scene lasts."""
from __future__ import annotations

LEAD = 0.6    # silence before the first line of a scene
GAP = 0.35    # pause between lines
TAIL = 0.9    # breathing room after the last line


def scene_lines(scene: dict) -> list[dict]:
    """Spoken lines in order. Narration comes first unless the scene sets narration_after."""
    dialogue = [{"speaker": d["speaker"], "text": d["text"]} for d in scene.get("dialogue", [])
                if d.get("text", "").strip()]
    narr = scene.get("narration", "")
    parts = narr if isinstance(narr, list) else [narr]          # narration may be split into lines
    narration = [{"speaker": "narrator", "text": t.strip()} for t in parts if t and t.strip()]
    return dialogue + narration if scene.get("narration_after") else narration + dialogue


def build(scenes: list[dict], line_durations: dict[tuple[str, int], float]) -> list[dict]:
    """Absolute timings. A scene lasts at least its script duration, longer if its speech needs it."""
    out, clock = [], 0.0
    for sc in scenes:
        lines, t = [], LEAD
        for i, ln in enumerate(scene_lines(sc)):
            d = line_durations[(sc["id"], i)]
            lines.append({**ln, "index": i, "start": clock + t, "end": clock + t + d})
            t += d + GAP
        speech_end = (t - GAP + TAIL) if lines else 0.0
        dur = round(max(float(sc["duration"]), speech_end), 3)
        out.append({"scene": sc, "start": round(clock, 3), "duration": dur, "lines": lines})
        clock += dur
    return out


def subtitle_cues(lines: list[dict], chunker) -> list[dict]:
    """Split each line into on-screen pieces timed by word count."""
    cues = []
    for ln in lines:
        pieces = chunker(ln["text"])
        total = sum(len(p.split()) for p in pieces) or 1
        t = ln["start"]
        for p in pieces:
            d = (ln["end"] - ln["start"]) * len(p.split()) / total
            cues.append({"text": p, "start": t, "end": t + d, "speaker": ln["speaker"]})
            t += d
    return cues
