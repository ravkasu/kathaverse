"""Visual polish layers (fx), new motions and cameras, and Episode 7's script."""
import json
from pathlib import Path

import pytest
from PIL import Image

from pipeline.animate import fx, motion
from pipeline.animate.__main__ import check

ROOT = Path(__file__).resolve().parents[1] / "channels" / "kathaverse"


def test_no_fx_leaves_frame_untouched():
    f = fx.FX({}, 64, 36)
    frame = Image.new("RGBA", (64, 36), (10, 200, 30, 255))
    assert f.after_characters(frame.copy(), 1.0).tobytes() == frame.tobytes()


def test_light_grades_and_darkens_corners():
    f = fx.FX({"light": "golden"}, 160, 90)
    frame = Image.new("RGBA", (160, 90), (128, 128, 128, 255))
    out = f.after_characters(frame, 0.5)
    corner, centre = out.getpixel((1, 1)), out.getpixel((80, 45))
    assert sum(corner[:3]) < sum(centre[:3])          # vignette
    assert centre[0] > centre[2]                       # warm tint


def test_particles_are_drawn_and_repeatable():
    a = fx.FX({"particles": "sparkles"}, 320, 180)
    b = fx.FX({"particles": "sparkles"}, 320, 180)
    base = Image.new("RGBA", (320, 180), (0, 0, 0, 255))
    fa, fb = a.after_characters(base.copy(), 2.0), b.after_characters(base.copy(), 2.0)
    assert fa.tobytes() == fb.tobytes()
    assert fa.getbbox() is not None and fa.convert("L").getextrema()[1] > 50


def test_glow_is_bigger_than_sprite_and_pulses():
    f = fx.FX({}, 320, 180)
    sprite = Image.new("RGBA", (40, 80), (0, 0, 0, 0))
    sprite.paste((255, 0, 0, 255), (10, 10, 30, 70))
    g1, pad = f.glow(sprite, "#ffe08a", 0.0)
    g2, _ = f.glow(sprite, "#ffe08a", 0.55)
    assert g1.size == (40 + 2 * pad, 80 + 2 * pad)
    assert g1.getchannel("A").getextrema()[1] != g2.getchannel("A").getextrema()[1]


def test_unknown_light_or_particles_rejected():
    with pytest.raises(ValueError):
        fx.FX({"light": "neon"}, 10, 10)
    with pytest.raises(ValueError):
        fx.FX({"particles": "confetti"}, 10, 10)


def test_rise_grows_up_into_place():
    c = {"id": "v", "x": 0.5, "motion": "rise"}
    early, late = motion.pose(c, 0.2, 10, 1920, 1080, 0.9), motion.pose(c, 6, 10, 1920, 1080, 0.9)
    assert early.y > late.y and early.scale < late.scale and early.alpha < late.alpha


def test_close_up_aims_at_target():
    z0, x0, _ = motion.camera("close-up", 0, 10, {"x": 0.3, "y": 0.5})
    z1, x1, _ = motion.camera("close-up", 10, 10, {"x": 0.3, "y": 0.5})
    assert z1 > z0 + 0.2 and x0 == pytest.approx(0.5) and x1 == pytest.approx(0.3)
    # push-in without a target is unchanged from before
    assert motion.camera("push-in", 10, 10) == pytest.approx((1.12, 0.5, 0.48))


def test_episode_7_is_renderable():
    m = json.loads((ROOT / "manifest.json").read_text())
    ep = json.loads((ROOT / "episodes" / "ep07-krishna-arjuna-gita.json").read_text())
    assert check(ep, m) == []


def test_check_reports_bad_light():
    m = json.loads((ROOT / "manifest.json").read_text())
    ep = {"voices": {}, "scenes": [{"id": "s1", "background": "jyotisar", "light": "neon", "particles": "confetti",
                                    "characters": []}]}
    errs = " ".join(check(ep, m))
    assert "unknown light" in errs and "unknown particles" in errs


def test_short_metadata_puts_shorts_and_viral_first():
    from pipeline.animate.review import styled
    t, d, tags = styled("short", "Why is Shiva blue? 💙 #Shorts", "Story.\n\n#Kathaverse #Shiva",
                        ["shiva", "shorts"], ["#Reels", "#Shorts"])
    assert t == "Why is Shiva blue? 💙 #shorts #viral"
    assert d.split("\n")[-1].split()[:2] == ["#shorts", "#viral"]
    assert tags[:2] == ["shorts", "viral"] and tags.count("shorts") == 1


def test_long_metadata_has_no_shorts_hashtags():
    from pipeline.animate.review import styled
    t, d, tags = styled("long", "Episode 9 | Kathaverse", "Story.\n\n#Reels #Shorts #Kathaverse",
                        ["kathaverse"], ["#shorts", "#viral", "#Trending"])
    assert t == "Episode 9 | Kathaverse"
    line = d.split("\n")[-1].split()
    assert line[0] == "#viral" and not {"#shorts", "#Shorts", "#Reels"} & set(line)
    assert tags[0] == "viral"


def test_short_title_stays_within_100_chars():
    from pipeline.animate.review import styled
    t, _, _ = styled("short", "x" * 120, "d" * 60, ["a"], [])
    assert len(t) <= 100 and t.endswith("#shorts #viral")


def test_swayed_rays_match_rotating_the_whole_beam_image():
    from PIL import Image, ImageChops
    light = next(k for k, v in fx.LIGHTS.items() if v[3])
    f = fx.FX({"light": light}, 320, 180)
    for ang in (-4, -1.3, 0, 2.7, 4):
        rot = f._rays.rotate(ang, resample=Image.BILINEAR)
        ox, oy = rot.width // 2 - int(320 * 0.82), rot.height // 2 + int(180 * 0.08)
        want = rot.crop((ox, oy, ox + 320, oy + 180)).getchannel("A")
        assert ImageChops.difference(want, f._swayed_rays(ang)).getextrema()[1] <= 1


def test_cinematic_cuts_go_to_the_speaker_and_never_flicker():
    from pipeline.animate import cinematic
    from pipeline.animate.render import speaks
    scene = {"characters": [{"id": "c-shiva"}, {"id": "c-king"}]}
    item = {"start": 10.0, "lines": [{"speaker": "narrator", "start": 10.6}, {"speaker": "shiva", "start": 13.0},
                                     {"speaker": "king", "start": 13.5}, {"speaker": "king", "start": 17.0}]}
    cuts = cinematic.shots(scene, item, speaks)
    assert cuts[0]["zoom"] == 1.0 and any(c.get("on") for c in cuts)
    assert all(b["at"] - a["at"] >= 1.4 for a, b in zip(cuts, cuts[1:]))


def test_cinematic_captions_keep_names_and_whole_sentences():
    from pipeline.animate.text import chunk_quiet
    assert chunk_quiet("Then sit. In my house, no one goes hungry.") == ["Then sit.", "In my house, no one goes hungry."]
    assert all(len(c.split()) <= 7 for c in chunk_quiet("one two three four five six seven eight nine ten eleven twelve"))


def test_cinematic_relight_keeps_the_outline():
    from pipeline.animate import assets, cinematic
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100"><circle cx="50" cy="50" r="30" fill="#a96"/></svg>'
    flat, lit = assets.rasterize(svg), cinematic.relight(svg, 100, 100, "lamp", assets.rasterize)
    assert flat.getbbox() == lit.getbbox() and flat.getpixel((50, 50)) != lit.getpixel((50, 50))
