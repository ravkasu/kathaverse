import copy
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from pipeline.assembly import audio, render, text, thumbnail
from pipeline.assembly.__main__ import build, build_metadata, check_output, needs_label, section_starts
from pipeline.config import load_config


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def style(cfg):
    return text.Style.from_config(cfg)


# ---------- text ----------
def test_split_runs_emoji_and_flags():
    runs = text.split_runs("Char Dhams of India 🇮🇳 now ❄️!")
    assert runs == [("Char Dhams of India ", False), ("🇮🇳", True), (" now ", False), ("❄️", True), ("!", False)]


def test_missing_glyph_uses_fallback(style):
    f = text._font(style.font, 50, 0)
    assert text.has_glyph(f, "A")
    if style.fallback_font and Path(style.fallback_font).exists():
        runs = text.font_runs("A → B", f, text._font(style.fallback_font, 50))
        assert [r[0] for r in runs] == ["A ", "→", " B"]


def test_wrap_prefers_dot_and_avoids_orphans(style):
    rows = text.wrap_line("3. KEDARNATH · Lord Shiva", style, 120, "heavy", 600)
    assert rows == ["3. KEDARNATH", "Lord Shiva"]
    rows = text.wrap_line("In 2013 a giant rock shielded it from the flood", style, 60, "demi", 700)
    assert len(rows) == 2 and all(len(r.split()) > 1 for r in rows)


def test_layers_stay_in_safe_zone(cfg, style):
    size = (1080, 1920)
    x0, y0, x1, y1 = text.safe_box("short", size, cfg)
    for layer, (x, y) in text.section_layers(["A heading", "a line", "another fairly long line of text here"],
                                             "short", size, cfg, style):
        bbox = layer.getbbox()
        assert bbox[0] >= x0 and bbox[2] <= x1 and bbox[1] >= y0 and bbox[3] <= y1


# ---------- render planning ----------
@pytest.mark.parametrize("clip,need,mode", [(20, 8, "trim"), (6, 8, "slow"), (2, 8, "loop"), (0, 8, "loop")])
def test_plan_speed(clip, need, mode):
    assert render.plan_speed(clip, need)[0] == mode


def test_letterbox_detection():
    assert render.letterboxed({"kind": "photo", "width": 3000, "height": 2000}, (1080, 1920))
    assert not render.letterboxed({"kind": "photo", "width": 2000, "height": 3000}, (1080, 1920))
    assert not render.letterboxed({"kind": "video", "width": 3000, "height": 2000}, (1080, 1920))


def test_needs_label():
    sec = {"photo_query": {"query": "x", "must_contain": "x"}}
    assert needs_label(sec, {"match": "generic"})
    assert not needs_label(sec, {"match": "real-photo"})
    assert not needs_label({}, {"match": "generic"})


# ---------- audio ----------
def test_audio_args_variants():
    silent = audio.build_args(10, None, [], {}, out="a.m4a")
    assert "anullsrc=r=48000:cl=stereo" in " ".join(silent)
    music = " ".join(audio.build_args(10, "m.mp3", [], {}, out="a.m4a"))
    assert "-stream_loop -1 -i m.mp3" in music and "afade=t=out" in music and "sidechaincompress" not in music
    both = " ".join(audio.build_args(10, "m.mp3", [{"section": "b", "path": "v.mp3"}], {"b": 4.0}, out="a.m4a"))
    assert "adelay=4150|4150" in both and "sidechaincompress" in both and "loudnorm" in both


# ---------- metadata ----------
def test_metadata_appends_credits_and_detects_synthetic():
    script = {"id": "x", "format": "short", "title": "T", "description": "D", "tags": ["a"],
              "contains_synthetic_media": False}
    manifest = {"credits": ["Video: A on Pixabay (u)"], "warnings": [], "music": None,
                "sections": [{"clip": {"synthetic": True}}]}
    meta = build_metadata(script, manifest, {"duration": 10, "width": 1, "height": 2})
    assert "Credits:\n• Video: A on Pixabay (u)" in meta["description"]
    assert meta["contains_synthetic_media"] is True


def test_check_output(cfg):
    script = {"format": "short", "sections": [{"duration": 30}, {"duration": 15}]}
    ok = {"width": 1080, "height": 1920, "duration": 45.02, "has_audio": True}
    assert check_output(ok, script, cfg) == []
    bad = {"width": 1920, "height": 1080, "duration": 40, "has_audio": False}
    assert len(check_output(bad, script, cfg)) == 3


# ---------- real end-to-end render (tiny) ----------
def test_end_to_end_render(tmp_path, cfg):
    small = copy.deepcopy(cfg)
    small["formats"]["short"].update({"resolution": [216, 384], "fps": 15, "min_duration": 1, "max_duration": 60})
    clip_path = tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=15",
                    "-t", "1", "-pix_fmt", "yuv420p", str(clip_path)], check=True)
    photo = tmp_path / "p.jpg"
    Image.new("RGB", (600, 400), (200, 120, 40)).save(photo)
    script = {"id": "t", "format": "short", "title": "Test video title", "description": "d" * 60,
              "tags": ["a", "b", "c"], "contains_synthetic_media": False, "hook": "Hook text",
              "sections": [{"id": "a", "duration": 2, "on_screen_text": ["Hello 🙏", "World → here"]},
                           {"id": "b", "duration": 1.5, "on_screen_text": ["Photo"],
                            "photo_query": {"query": "x", "must_contain": "x"}}]}
    manifest = {"credits": [], "warnings": [], "music": None, "narration": [], "sections": [
        {"id": "a", "clip": {"kind": "video", "path": str(clip_path), "duration": 1.0, "match": "generic",
                             "width": 320, "height": 240}},
        {"id": "b", "clip": {"kind": "photo", "path": str(photo), "duration": 0, "match": "real-photo",
                             "width": 600, "height": 400}}]}
    meta = build(small, script, manifest, tmp_path / "out", log=lambda *a: None)
    assert meta["checks"] == []
    assert meta["resolution"] == [216, 384] and abs(meta["duration"] - 3.5) < 0.2
    assert (tmp_path / "out/thumbnail.jpg").exists()
    assert section_starts(script) == {"a": 0.0, "b": 2.0}
