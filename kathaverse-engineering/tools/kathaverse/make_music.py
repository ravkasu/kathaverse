"""Original background music for Kathaverse: a soft tanpura-style drone (Pa, Sa', Sa', Sa)
with a warm pad and a few gentle bell notes. Made from scratch with numpy + FFmpeg, so it is
free to use and monetise (no licence, no Content ID). Loops cleanly (the pipeline loops it).

    python tools/kathaverse/make_music.py  ->  assets/music/kathaverse-original-diya-drone.mp3
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 44100
SEC = 64.0
SA = 138.59  # C#3
OUT = Path(__file__).resolve().parents[2] / "assets/music/kathaverse-original-diya-drone.mp3"


def ks_pluck(freq, dur, rng, bright=0.5):
    """Karplus-Strong plucked string with a buzzy (jivari-like) touch."""
    n = int(SR * dur)
    p = int(SR / freq)
    buf = rng.uniform(-1, 1, p) * bright
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.4985 * (buf[i % p] + buf[(i + 1) % p])
    return out


def main():
    rng = np.random.default_rng(7)
    n = int(SR * SEC)
    mix = np.zeros(n + SR * 8)
    cycle = [SA * 1.5 / 2, SA, SA, SA / 2]  # Pa (low), Sa', Sa', Sa (low)
    step = 1.0
    t, k = 0.0, 0
    pluck_cache = {}
    while t < SEC:
        f = cycle[k % 4]
        if f not in pluck_cache:
            pluck_cache[f] = ks_pluck(f, 6.0, rng)
        s = int(t * SR)
        p = pluck_cache[f]
        mix[s:s + len(p)] += p * 0.35
        t += step if k % 4 != 3 else step * 1.6
        k += 1
    # wrap the tail so the loop is seamless
    tail = mix[n:]
    mix = mix[:n]
    mix[:len(tail)] += tail
    tt = np.arange(n) / SR
    # warm pad: Sa + Pa + Sa' sine with slow swell (period divides SEC exactly)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * tt * 2 / SEC)
    pad = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((SA / 2, 0.5), (SA * 0.75, 0.25), (SA, 0.3), (SA * 2, 0.08)))
    mix += 0.06 * pad * swell
    # gentle bell notes (Sa, Re, Ga, Pa, Dha pentatonic, upper octave)
    scale = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    for bt in np.arange(4.0, SEC - 4, 8.0):
        f = SA * 4 * scale[rng.integers(len(scale))]
        s = int(bt * SR)
        d = np.arange(int(SR * 4)) / SR
        bell = (np.sin(2 * np.pi * f * d) + 0.3 * np.sin(2 * np.pi * f * 2.76 * d)) * np.exp(-d * 1.2)
        mix[s:s + len(bell)] += 0.05 * bell
    mix /= np.max(np.abs(mix)) * 1.15
    raw = (mix * 32767).astype(np.int16).tobytes()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-af", "aecho=0.8:0.7:60|130:0.25|0.15,lowpass=f=6000,loudnorm=I=-20",
                    "-ar", str(SR), "-ac", "2", "-b:a", "160k", str(OUT)], input=raw, check=True)
    print(OUT)


if __name__ == "__main__":
    sys.exit(main())
