"""Sound effects synthesised with FFmpeg: our own sounds, so no licence or Content ID risk.

Scenes list effects by name ("whoosh", "temple bells", {"name": "snap", "at": 6.0}); names are
matched by keyword to one of the recipes below. Unknown names are skipped.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

# FFmpeg lavfi graphs, each producing a short mono sound.
RECIPES = {
    "whoosh": "anoisesrc=d=0.9:c=pink:a=0.6,highpass=f=500,lowpass=f=4000,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.55",
    "chime": "aevalsrc='0.35*(sin(2*PI*1046*t)+0.6*sin(2*PI*1568*t))*exp(-2.2*t)':d=1.6",
    "bell": "aevalsrc='0.35*(sin(2*PI*660*t)+0.5*sin(2*PI*1320*t)+0.25*sin(2*PI*1990*t))*exp(-1.4*t)':d=2.6",
    "snap": "anoisesrc=d=0.09:c=white:a=0.9,highpass=f=1800,afade=t=out:d=0.09",
    "thump": "aevalsrc='0.9*sin(2*PI*(90-50*t)*t)*exp(-9*t)':d=0.4",
    "sparkle": "aevalsrc='0.22*sin(2*PI*(1800+2200*t)*t)*exp(-2.5*t)*(0.6+0.4*sin(2*PI*14*t))':d=1.2",
    "drumroll": "anoisesrc=d=1.6:c=brown:a=0.9,lowpass=f=900,tremolo=f=16:d=0.9,afade=t=in:d=0.3,afade=t=out:st=1.2:d=0.4",
    "roar": "anoisesrc=d=1.3:c=brown:a=1,lowpass=f=380,tremolo=f=28:d=0.7,afade=t=in:d=0.25,afade=t=out:st=0.7:d=0.6",
    "wind": "anoisesrc=d=3:c=brown:a=0.5,lowpass=f=700,afade=t=in:d=1,afade=t=out:st=2:d=1",
    "birds": "aevalsrc='0.12*sin(2*PI*(3200+900*sin(2*PI*9*t))*t)*lt(mod(t\\,0.55)\\,0.13)':d=2.2",
    "knock": "aevalsrc='0.8*(sin(2*PI*420*t)+0.5*sin(2*PI*890*t))*exp(-38*t)':d=0.2",
    "waves": "anoisesrc=d=6:c=pink:a=0.5,lowpass=f=1100,volume='0.35+0.65*pow(sin(PI*t/6)\\,2)':eval=frame,afade=t=in:d=1,afade=t=out:st=4.5:d=1.5",
    "veena": "aevalsrc='0.275*sin(2*PI*146.83*(t-0))*exp(-1.3*(t-0))+0.1925*sin(2*PI*293.66*(t-0))*exp(-1.8*(t-0))+0.12100000000000001*sin(2*PI*440.49*(t-0))*exp(-2.6*(t-0))+0.066*sin(2*PI*587.32*(t-0))*exp(-3.4*(t-0))+0.044000000000000004*sin(2*PI*734.1500000000001*(t-0))*exp(-4.5*(t-0))':d=4,afade=t=out:st=3:d=1",
    "veenaphrase": "aevalsrc='gte(t\\,0)*(0.21*sin(2*PI*293.66*(t-0))*exp(-1.3*(t-0))+0.147*sin(2*PI*587.32*(t-0))*exp(-1.8*(t-0))+0.0924*sin(2*PI*880.98*(t-0))*exp(-2.6*(t-0))+0.05039999999999999*sin(2*PI*1174.64*(t-0))*exp(-3.4*(t-0))+0.0336*sin(2*PI*1468.3000000000002*(t-0))*exp(-4.5*(t-0)))+gte(t\\,0.42)*(0.21*sin(2*PI*369.99*(t-0.42))*exp(-1.3*(t-0.42))+0.147*sin(2*PI*739.98*(t-0.42))*exp(-1.8*(t-0.42))+0.0924*sin(2*PI*1109.97*(t-0.42))*exp(-2.6*(t-0.42))+0.05039999999999999*sin(2*PI*1479.96*(t-0.42))*exp(-3.4*(t-0.42))+0.0336*sin(2*PI*1849.95*(t-0.42))*exp(-4.5*(t-0.42)))+gte(t\\,0.84)*(0.21*sin(2*PI*440*(t-0.84))*exp(-1.3*(t-0.84))+0.147*sin(2*PI*880*(t-0.84))*exp(-1.8*(t-0.84))+0.0924*sin(2*PI*1320*(t-0.84))*exp(-2.6*(t-0.84))+0.05039999999999999*sin(2*PI*1760*(t-0.84))*exp(-3.4*(t-0.84))+0.0336*sin(2*PI*2200*(t-0.84))*exp(-4.5*(t-0.84)))+gte(t\\,1.26)*(0.21*sin(2*PI*493.88*(t-1.26))*exp(-1.3*(t-1.26))+0.147*sin(2*PI*987.76*(t-1.26))*exp(-1.8*(t-1.26))+0.0924*sin(2*PI*1481.6399999999999*(t-1.26))*exp(-2.6*(t-1.26))+0.05039999999999999*sin(2*PI*1975.52*(t-1.26))*exp(-3.4*(t-1.26))+0.0336*sin(2*PI*2469.4*(t-1.26))*exp(-4.5*(t-1.26)))+gte(t\\,1.9)*(0.21*sin(2*PI*440*(t-1.9))*exp(-1.3*(t-1.9))+0.147*sin(2*PI*880*(t-1.9))*exp(-1.8*(t-1.9))+0.0924*sin(2*PI*1320*(t-1.9))*exp(-2.6*(t-1.9))+0.05039999999999999*sin(2*PI*1760*(t-1.9))*exp(-3.4*(t-1.9))+0.0336*sin(2*PI*2200*(t-1.9))*exp(-4.5*(t-1.9)))+gte(t\\,2.4)*(0.21*sin(2*PI*587.33*(t-2.4))*exp(-1.3*(t-2.4))+0.147*sin(2*PI*1174.66*(t-2.4))*exp(-1.8*(t-2.4))+0.0924*sin(2*PI*1761.9900000000002*(t-2.4))*exp(-2.6*(t-2.4))+0.05039999999999999*sin(2*PI*2349.32*(t-2.4))*exp(-3.4*(t-2.4))+0.0336*sin(2*PI*2936.65*(t-2.4))*exp(-4.5*(t-2.4)))':d=6,afade=t=out:st=4.8:d=1.2",
    "drop": "aevalsrc='0.6*sin(2*PI*(700+1500*t)*t)*exp(-16*t)':d=0.4,aecho=0.8:0.7:180|360:0.4|0.2",
    "pop": "aevalsrc='0.5*sin(2*PI*(500+900*t)*t)*exp(-25*t)':d=0.25",
}

KEYWORDS = [  # first match wins
    ("chisel", "knock"), ("sea waves", "waves"),
    ("snap", "snap"), ("match", "snap"), ("click", "snap"),
    ("whoosh", "whoosh"), ("zoom", "whoosh"), ("rush", "whoosh"),
    ("bell", "bell"), ("chime", "chime"), ("veena phrase", "veenaphrase"), ("veena", "veena"), ("water drop", "drop"), ("choir", "chime"),
    ("sparkle", "sparkle"), ("magic", "sparkle"), ("glow", "sparkle"),
    ("thump", "thump"), ("landing", "thump"), ("drum", "drumroll"),
    ("roar", "roar"), ("growl", "roar"), ("tiger", "roar"),
    ("wind", "wind"), ("bird", "birds"), ("squeak", "pop"), ("pop", "pop"), ("peacock", "pop"),
]

VOLUME = 0.55


def recipe_for(name: str) -> str | None:
    n = name.lower()
    for key, recipe in KEYWORDS:
        if key in n:
            return recipe
    return None


def render(recipe: str, out_dir: Path) -> Path:
    """Make (once) and return the wav for a recipe."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{recipe}.wav"
    if not path.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", RECIPES[recipe], "-ac", "1",
                        "-ar", "48000", str(path)], check=True)
    return path


def cues(items: list[dict], out_dir: Path, make=render) -> list[dict]:
    """[{path, start}] for every effect in the timeline. Plain names play 0.4 s into the scene."""
    out = []
    for it in items:
        for s in it["scene"].get("sfx", []) or []:
            name, at = (s.get("name", ""), float(s.get("at", 0.4))) if isinstance(s, dict) else (s, 0.4)
            recipe = recipe_for(name)
            if recipe and at < it["duration"]:
                out.append({"path": str(make(recipe, out_dir)), "start": round(it["start"] + at, 3),
                            "scene_id": it["scene"]["id"]})
    return out
