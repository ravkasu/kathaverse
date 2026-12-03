"""Build the soundtrack: music (looped, faded), narration placed per section, music ducked under voice."""
from __future__ import annotations

import subprocess
from pathlib import Path


def build_args(total: float, music: str | None, narration: list[dict], starts: dict[str, float],
               music_volume: float = 0.35, out: str = "audio.m4a") -> list[str]:
    inputs, graph = [], []
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        fade_out = max(total - 2.0, 0)
        graph.append(f"[0:a]atrim=0:{total},asetpts=PTS-STARTPTS,volume={music_volume},"
                     f"afade=t=in:d=0.6,afade=t=out:st={fade_out:.2f}:d=2[mus]")
    voice_labels = []
    for i, n in enumerate(narration):
        idx = (1 if music else 0) + i
        inputs += ["-i", n["path"]]
        delay = int(starts[n["section"]] * 1000) + 150
        graph.append(f"[{idx}:a]aresample=48000,adelay={delay}|{delay}[v{i}]")
        voice_labels.append(f"[v{i}]")
    if voice_labels:
        graph.append(f"{''.join(voice_labels)}amix=inputs={len(voice_labels)}:normalize=0,apad=whole_dur={total}[voice]")
        if music:
            graph.append("[voice]asplit=2[vk][vm]")
            graph.append("[mus][vk]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck]")
            graph.append("[duck][vm]amix=inputs=2:normalize=0[mix]")
        else:
            graph.append("[voice]anull[mix]")
    elif music:
        graph.append("[mus]anull[mix]")
    else:
        # No music, no voice: a silent track so every player and YouTube get a normal file.
        return ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", f"{total}", "-c:a", "aac", "-b:a", "128k", out]
    graph.append(f"[mix]atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    return ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(graph),
            "-map", "[out]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{total}", out]


def build(total, music, narration, starts, music_volume, out: Path) -> Path:
    cmd = build_args(total, music, narration, starts, music_volume, str(out))
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"audio mix failed: {p.stderr.decode(errors='ignore')[-800:]}")
    return out


def mux(video: Path, audio: Path, out: Path) -> Path:
    p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(audio),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
                        "-shortest", "-movflags", "+faststart", str(out)], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"mux failed: {p.stderr.decode(errors='ignore')[-800:]}")
    return out
