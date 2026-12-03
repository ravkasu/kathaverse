"""Motion paths for characters and the camera. Pure functions of time, easy to test."""
from __future__ import annotations

import math
from dataclasses import dataclass

MOTIONS = {"idle", "wave", "hop", "fly-across", "ride", "float-down", "land", "enter-left",
           "orbit", "spin-in", "fade-in", "float", "write", "rise", "sway"}
CAMERAS = {"static", "push-in", "pull-out", "pan-right", "pan-left", "drift", "close-up"}


@dataclass
class Pose:
    x: float              # anchor x in px (bottom-centre for figures, centre for props)
    y: float              # anchor y in px
    scale: float = 1.0
    rot: float = 0.0      # degrees, counter-clockwise
    alpha: float = 1.0
    z: float = 0.0        # draw order: lower first
    visible: bool = True


def clamp(u: float) -> float:
    return 0.0 if u < 0 else 1.0 if u > 1 else u


def ease_out(u: float) -> float:
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in_out(u: float) -> float:
    u = clamp(u)
    return u * u * (3 - 2 * u)


def pose(char: dict, t: float, dur: float, W: int, H: int, ground: float, seed: int = 0) -> Pose:
    """Where a character is at time t (seconds into its scene)."""
    motion = char.get("motion", "idle")
    if motion not in MOTIONS:
        raise ValueError(f"unknown motion {motion!r} for {char.get('id')}")
    start = float(char.get("start", 0.0))
    bx = float(char.get("x", 0.5)) * W
    by = float(char.get("y", ground)) * H
    lt = t - start
    if lt < 0:
        return Pose(bx, by, visible=False)
    ph = seed * 1.7
    p = Pose(bx, by + math.sin(2 * math.pi * lt / 2.4 + ph) * 0.004 * H,
             1 + 0.006 * math.sin(2 * math.pi * lt / 3.1 + ph))
    if start > 0 or motion == "fade-in":
        p.alpha = clamp(lt / 0.8)
    active = max(dur - start, 0.1)

    if motion == "wave":
        p.rot = 3 * math.sin(2 * math.pi * lt * 1.2)
    elif motion == "hop":
        p.y = by - abs(math.sin(math.pi * lt / 0.45)) * 0.035 * H
    elif motion == "fly-across":
        p.x = (-0.25 + 1.5 * ease_in_out(lt / active)) * W
        p.y = by + math.sin(2 * math.pi * lt / 1.6) * 0.03 * H
        p.rot = -4 + 2 * math.sin(2 * math.pi * lt / 1.6)
    elif motion == "ride":
        p.y = by + math.sin(2 * math.pi * lt / 1.3) * 0.025 * H
        p.rot = 2.5 * math.sin(2 * math.pi * lt / 2.6)
    elif motion == "float-down":
        k = ease_out(lt / min(4.0, active))
        p.y = by - (1 - k) * 1.0 * H + math.sin(2 * math.pi * lt / 2.0) * 0.01 * H
    elif motion == "land":
        p.y = by - (1 - ease_out(lt / 1.1)) * 1.1 * H
        if 1.1 <= lt < 1.4:                     # small squash on touchdown
            p.scale *= 1 - 0.04 * math.sin(math.pi * (lt - 1.1) / 0.3)
    elif motion == "enter-left":
        k = clamp(lt / 1.6)
        p.x = -0.15 * W + (bx + 0.15 * W) * ease_out(k)
        if k < 1:
            p.y = by - abs(math.sin(math.pi * lt / 0.3)) * 0.02 * H
    elif motion == "orbit":
        radius = float(char.get("radius", 0.25)) * W
        loops = int(char.get("loops", 3))
        theta = math.pi / 2 + 2 * math.pi * loops * ease_in_out(lt / max(active - 2.5, 1.0))
        z = math.sin(theta)                     # +1 = in front of the circle centre
        p.x = bx + radius * math.cos(theta)
        p.y = by + 0.05 * H * z
        p.scale *= 1 + 0.08 * z
        p.z = z
    elif motion == "spin-in":
        u = clamp(lt / active)
        p.x, p.y = W / 2, H * 0.78
        p.rot = lt * 400
        p.scale = max(0.05, 1 - 0.92 * u)
    elif motion == "write":                      # busy writing: quick small nods
        p.rot = 1.5 * math.sin(2 * math.pi * lt * 2.5)
        p.y = by - abs(math.sin(2 * math.pi * lt * 1.25)) * 0.006 * H
    elif motion == "rise":                       # grows up out of the ground (a giant form appearing)
        k = ease_out(lt / min(3.0, active))
        p.y = by + (1 - k) * 0.35 * H
        p.scale *= 0.6 + 0.4 * k
        p.alpha = min(p.alpha, clamp(lt / 1.2))
    elif motion == "sway":                       # gentle side-to-side, e.g. someone unsure
        p.rot = 2.2 * math.sin(2 * math.pi * lt / 3.4 + ph)
        p.x = bx + math.sin(2 * math.pi * lt / 3.4 + ph) * 0.006 * W
    elif motion == "float":
        p.y = by + math.sin(2 * math.pi * lt / 1.8) * 0.012 * H
        p.scale *= 1 + 0.04 * math.sin(2 * math.pi * lt / 1.2)
    return p


def camera(kind: str, t: float, dur: float, target: dict | None = None) -> tuple[float, float, float]:
    """(zoom, centre_x, centre_y) as fractions of the frame. `target` {"x", "y"} aims push-in,
    pull-out and close-up at a point instead of the centre."""
    if kind not in CAMERAS:
        raise ValueError(f"unknown camera {kind!r}")
    u = ease_in_out(t / max(dur, 0.1))
    tx, ty = (float(target.get("x", 0.5)), float(target.get("y", 0.48))) if target else (0.5, 0.48)
    if kind == "push-in":
        return 1 + 0.12 * u, 0.5 + (tx - 0.5) * u, 0.48 + (ty - 0.48) * u
    if kind == "pull-out":
        return 1.12 - 0.12 * u, tx + (0.5 - tx) * u, ty + (0.48 - ty) * u
    if kind == "close-up":                       # slow dramatic push toward the target
        return 1 + 0.28 * u, 0.5 + (tx - 0.5) * u, 0.48 + (ty - 0.48) * u
    if kind == "drift":                          # slow handheld-style float across the scene
        return 1.07, 0.47 + 0.06 * u + 0.004 * math.sin(t * 0.8), 0.5 - 0.02 * u + 0.004 * math.sin(t * 0.6)
    if kind == "pan-right":
        return 1.1, 0.46 + 0.08 * u, 0.5
    if kind == "pan-left":
        return 1.1, 0.54 - 0.08 * u, 0.5
    return 1 + 0.02 * u, 0.5, 0.5


def blinking(t: float, seed: int) -> bool:
    return (t + seed * 1.3) % 3.7 < 0.13
