"""Original devotional score for cinematic episodes: tanpura, slow strings, bansuri, low drum, in D, with
quiet and full passages. Made from scratch (numpy + FFmpeg): free to use and monetise. Loops cleanly.

    python tools/kathaverse/make_music_cinematic.py  ->  assets/music/kathaverse-original-lamplight.mp3
"""
import subprocess
from pathlib import Path

import numpy as np
import scipy.signal as ss

SR, SEC, D = 48000, 100.8, 146.83
N = int(SR * SEC)
OUT = Path(__file__).resolve().parents[2] / "assets/music/kathaverse-original-lamplight.mp3"
rng = np.random.default_rng(21)
buf = np.zeros(N)


def add(at, x, k):
    idx = (int(at * SR) + np.arange(len(x))) % N              # wraps round, so the loop has no seam
    np.add.at(buf, idx, x * k)


def pluck(f, d=5.0):
    t = np.arange(int(d * SR)) / SR
    return sum(np.sin(2 * np.pi * f * h * t * (1 + .00012 * h)) * np.exp(-t * (.55 + .16 * h)) * (1 - np.exp(-t * (9 + 30 / h))) / h ** .85 for h in range(1, 15)) * .12


def strings(f, at, d, k):
    t = np.arange(int(d * SR)) / SR
    a, r = min(2.6, d * .4), min(3.2, d * .45)
    e = np.clip(np.minimum(t / a, (d - t) / r), 0, 1)
    e = np.sin(e * np.pi / 2) ** 2
    x = 0
    for det in (-.0032, .0017, .004, -.0011):
        ph = 2 * np.pi * f * (1 + det) * t + .10 * np.sin(2 * np.pi * 5.1 * t + det * 900) * f / 200 + rng.uniform(0, 6)
        x = x + sum(np.sin(h * ph) / h ** 1.55 for h in range(1, 9))
    add(at, x * e, k)


def flute(notes, at, k):
    fr = np.concatenate([np.full(int(d * SR), D * 2 * q) for q, d in notes])
    am = np.concatenate([1 - .25 * np.linspace(0, 1, int(d * SR)) for _, d in notes])
    w = int(.09 * SR)
    win = np.hanning(w) / np.hanning(w).sum()
    fr = np.exp(ss.fftconvolve(np.pad(np.log(fr), w, mode="edge"), win, "same")[w:-w])
    am = ss.fftconvolve(am, np.hanning(4 * w) / np.hanning(4 * w).sum(), "same")
    t = np.arange(len(fr)) / SR
    ph = 2 * np.pi * np.cumsum(fr * (1 + .006 * np.sin(2 * np.pi * 5.3 * t) * np.clip(t, 0, 1))) / SR
    br = ss.lfilter(*ss.butter(2, [900, 4200], "band", fs=SR), rng.standard_normal(len(fr)))
    add(at, (np.sin(ph) + .34 * np.sin(2 * ph) + .12 * np.sin(3 * ph) + .16 * br) * am, k)


def drum(at, k):
    t = np.arange(int(2.4 * SR)) / SR
    add(at, np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 16)))) * np.exp(-t * 2.6), k)


cyc = [pluck(f) for f in (D * .75, D, D, D / 2)]
for i in range(96):
    add(i * 1.05, cyc[i % 4], .5)
S = 4 / 3
for i, (ch, k) in enumerate((((1, 1.5), .016), ((1, 1.5, 2), .020), ((8 / 9, S, 5 / 3), .022), ((1, 1.5, 2), .022), ((5 / 6, 5 / 4, 5 / 3, 2), .026), ((S / 2 * 1, S, 5 / 3, 2), .030),
                            ((.75, 1.5, 15 / 8, 9 / 4), .032), ((.5, 1, 1.5, 2, 2.5, 3), .036), ((.5, 1, 1.25, 1.5, 2, 2.5), .030), ((S / 2, 1, S, 2), .024), ((.75, 1.5, 9 / 4), .020), ((1, 1.5), .016))):
    for q in ch:
        strings(D * q, i * 8.4, 11.0, k)
P, A = 1.5, 5 / 3
flute([(P, 1.6), (A, .5), (P, 2.0), (5 / 4, .7), (9 / 8, .6), (1, 2.6)], 9.5, .10)
flute([(5 / 4, .9), (S, .5), (P, 2.2), (S, .5), (5 / 4, .6), (9 / 8, 2.4)], 27.0, .10)
flute([(P, .8), (A, .6), (2, 2.6), (15 / 8, .4), (A, .6), (P, 2.6)], 43.5, .12)
flute([(2, 1.2), (9 / 4, .5), (5 / 2, 2.8), (9 / 4, .5), (2, .6), (A, .6), (P, 2.8)], 59.5, .13)
flute([(5 / 4, .8), (9 / 8, .6), (1, 3.4)], 76.0, .09)
for at, k in ((42, .3), (50.4, .4), (54.6, .3), (58.8, .7), (63, .3), (67.2, .4), (75.6, .25)):
    drum(at, k)
ir = [ss.lfilter(*ss.butter(1, 3200, fs=SR), rng.standard_normal(int(3.2 * SR)) * np.exp(-np.arange(int(3.2 * SR)) / SR * 2.1)) for _ in range(2)]
F = np.fft.rfft(buf)
st = np.stack([buf + .6 * np.fft.irfft(F * np.fft.rfft(x / np.sqrt((x ** 2).sum()), N), N) for x in ir], 1)
st /= np.abs(st).max() / .8
OUT.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-18:TP=-2:LRA=14", "-ar", "48000", "-b:a", "160k", str(OUT)],
               input=st.astype(np.float32).tobytes(), check=True)
print(OUT)
