"""Tests for pipeline.animate (no network: TTS and ffprobe are mocked)."""
import json
from pathlib import Path

import numpy as np
import pytest

from pipeline.animate import assets, motion, render, text, timeline, voice
from pipeline.animate.__main__ import check

REPO = Path(__file__).resolve().parents[1]
KATHA = REPO / "channels" / "kathaverse"
W, H = 1920, 1080


# --- motion -------------------------------------------------------------------------------
def test_fly_across_goes_left_to_right():
    c = {"id": "m", "motion": "fly-across", "x": 0.5, "y": 0.5}
    xs = [motion.pose(c, t, 10, W, H, 0.9).x for t in (0, 5, 10)]
    assert xs[0] < 0 < W < xs[2] and xs[0] < xs[1] < xs[2]


def test_land_ends_on_the_ground():
    c = {"id": "k", "motion": "land", "x": 0.2}
    assert motion.pose(c, 0, 10, W, H, 0.9).y < 0
    assert abs(motion.pose(c, 3, 10, W, H, 0.9).y - 0.9 * H) < 0.01 * H


def test_orbit_passes_behind_and_ends_in_front():
    c = {"id": "g", "motion": "orbit", "x": 0.5, "radius": 0.3}
    zs = [motion.pose(c, t, 20, W, H, 0.9).z for t in np.linspace(0, 20, 200)]
    assert min(zs) < -0.9 and zs[-1] > 0.99


def test_start_hides_then_fades_in():
    c = {"id": "f", "motion": "float", "start": 2.0}
    assert not motion.pose(c, 1.0, 10, W, H, 0.9).visible
    assert 0 < motion.pose(c, 2.4, 10, W, H, 0.9).alpha < 1
    assert motion.pose(c, 4.0, 10, W, H, 0.9).alpha == 1


def test_unknown_motion_and_camera_are_rejected():
    with pytest.raises(ValueError):
        motion.pose({"id": "x", "motion": "moonwalk"}, 0, 1, W, H, 0.9)
    with pytest.raises(ValueError):
        motion.camera("dolly-zoom", 0, 1)


def test_push_in_zooms():
    assert motion.camera("push-in", 0, 10)[0] == 1
    assert motion.camera("push-in", 10, 10)[0] > 1.1


# --- timeline -----------------------------------------------------------------------------
def test_narration_order():
    sc = {"narration": "N", "dialogue": [{"speaker": "kavi", "text": "D"}]}
    assert [l["speaker"] for l in timeline.scene_lines(sc)] == ["narrator", "kavi"]
    assert [l["speaker"] for l in timeline.scene_lines({**sc, "narration_after": True})] == ["kavi", "narrator"]


def test_scene_stretches_to_fit_speech():
    scenes = [{"id": "a", "duration": 5, "narration": "x"},
              {"id": "b", "duration": 20, "narration": ""}]
    items = timeline.build(scenes, {("a", 0): 9.0})
    assert items[0]["duration"] == pytest.approx(timeline.LEAD + 9.0 + timeline.TAIL)
    assert items[1]["start"] == pytest.approx(items[0]["duration"]) and items[1]["duration"] == 20
    ln = items[0]["lines"][0]
    assert ln["start"] == pytest.approx(timeline.LEAD) and ln["end"] == pytest.approx(timeline.LEAD + 9)


def test_subtitle_cues_cover_the_line():
    lines = [{"text": "one two three four. five six seven eight nine", "start": 1.0, "end": 4.0,
              "speaker": "kavi"}]
    cues = timeline.subtitle_cues(lines, text.chunk_words)
    assert cues[0]["start"] == 1.0 and cues[-1]["end"] == pytest.approx(4.0)
    assert " ".join(c["text"] for c in cues) == lines[0]["text"]


def test_chunk_words_keeps_all_words_and_size():
    s = "Two brothers. One magical fruit. And a race around the entire world and back again"
    chunks = text.chunk_words(s, 8)
    assert " ".join(chunks) == s and all(len(c.split()) <= 10 for c in chunks)


def test_emoji_runs():
    assert text.runs("Hi 🌍 there") == [("Hi ", False), ("🌍", True), (" there", False)]


# --- voice --------------------------------------------------------------------------------
def test_synthesize_caches_and_uses_speaker_voice(tmp_path):
    calls = []

    def say(t, cfg, path):
        calls.append(cfg["voice"])
        Path(path).write_bytes(b"x")

    voices = {"narrator": {"voice": "N"}, "kavi": {"voice": "K"}}
    jobs = [{"scene": "s1", "index": 0, "speaker": "kavi", "text": "hi"},
            {"scene": "s1", "index": 1, "speaker": "narrator", "text": "yo"}]
    out = voice.synthesize(jobs, voices, tmp_path, say=say, probe=lambda p: 1.5)
    assert calls == ["K", "N"] and out[("s1", 0)]["duration"] == 1.5
    voice.synthesize(jobs, voices, tmp_path, say=say, probe=lambda p: 1.5)
    assert len(calls) == 2  # cached


def test_rms_is_normalised():
    sig = np.concatenate([np.zeros(100), np.ones(100) * 1000, np.ones(100) * 500]).astype(np.float32)
    env = voice.normalise_rms(sig, 100)
    assert env == [0.0, 1.0, 0.5]


# --- art + rendering helpers ---------------------------------------------------------------
def test_variant_hides_the_other_groups():
    svg = '<g id="eyes-open"/><g id="eyes-closed"/><g id="mouth-open"/><g id="mouth-closed"/>'
    v = assets.variant(svg, eyes="closed", mouth="open")
    assert '<g id="eyes-open" display="none"' in v and '<g id="mouth-closed" display="none"' in v
    assert '<g id="eyes-closed"/>' in v and '<g id="mouth-open"/>' in v


def test_every_character_has_face_groups():
    m = json.loads((KATHA / "manifest.json").read_text())
    for cid, spec in m["characters"].items():
        if "svg" in spec and spec["kind"] not in ("prop", "object"):
            s = (KATHA / spec["svg"]).read_text()
            assert '<g id="eyes-open"' in s and '<g id="eyes-closed"' in s, cid
            if cid not in ("peacock",):
                assert '<g id="mouth-open"' in s and '<g id="mouth-closed"' in s, cid


def test_composite_nests_layers():
    spec = {"viewBox": "0 0 900 600", "layers": [{"svg": "characters/fruit.svg", "x": 1, "y": 2,
                                                  "width": 30, "height": 30}]}
    out = assets.composite(spec, KATHA)
    assert out.count("<svg") == 2 and 'x="1" y="2" width="30" height="30" viewBox="0 0 300 300"' in out


def test_mouth_follows_speaker_and_envelope():
    lines = [{"start": 0, "end": 2, "speaker": "murugan", "scene_id": "s", "index": 0}]
    env = {("s", 0): [0.0, 0.9]}
    assert render.mouth_state("murugan-riding", 1 / 24, lines, env, 24) == "open"
    assert render.mouth_state("murugan", 0.0, lines, env, 24) == "closed"
    assert render.mouth_state("ganesha", 1 / 24, lines, env, 24) == "closed"
    assert not render.speaks("kavi", "narrator")


def test_mix_places_each_voice_and_ducks_music():
    lines = [{"path": "a.mp3", "start": 1.5}, {"path": "b.mp3", "start": 10.0}]
    args = render.mix_args(20, "m.mp3", lines, "out.m4a")
    graph = args[args.index("-filter_complex") + 1]
    assert "adelay=1500|1500" in graph and "adelay=10000|10000" in graph and "sidechaincompress" in graph
    assert args[-1] == "out.m4a"


def test_episode_1_is_renderable():
    ep = json.loads((KATHA / "episodes" / "ep01-ganesha-murugan-race.json").read_text())
    m = json.loads((KATHA / "manifest.json").read_text())
    assert check(ep, m) == []
    assert ep["contains_synthetic_media"] is False and ep["sources"]


def test_check_reports_problems():
    ep = {"voices": {"narrator": {}}, "scenes": [
        {"id": "s1", "background": "nowhere", "camera_motion": "wobble", "narration": "",
         "dialogue": [{"speaker": "ghost", "text": "boo"}],
         "characters": [{"id": "fruit", "motion": "float", "attach": {"to": "kavi"}}]}]}
    m = json.loads((KATHA / "manifest.json").read_text())
    errs = " ".join(check(ep, m))
    for word in ("background", "camera", "attached", "ghost"):
        assert word in errs


# --- shorts, hashtags, review gate ------------------------------------------------------
from pipeline.animate import review, shorts  # noqa: E402


def _items():
    return [{"scene": {"id": "a"}, "start": 0.0, "duration": 10.0,
             "lines": [{"speaker": "kavi", "text": "hi", "start": 1.0, "end": 2.0, "index": 0}]},
            {"scene": {"id": "b"}, "start": 10.0, "duration": 20.0,
             "lines": [{"speaker": "narrator", "text": "yo", "start": 11.0, "end": 13.0, "index": 0}]}]


def test_short_plan_and_lines_are_retimed():
    parts = shorts.plan({"id": "s", "from_scenes": ["b", "a"]}, _items())
    assert [p["offset"] for p in parts] == [0.0, 20.0]
    lines = shorts.short_lines(parts)
    assert lines[0]["start"] == pytest.approx(1.0) and lines[1]["start"] == pytest.approx(21.0)
    with pytest.raises(ValueError):
        shorts.plan({"id": "s", "from_scenes": ["zzz"]}, _items())


def test_reframe_follows_the_speaker():
    a = ({"id": "kavi"}, motion.Pose(300, 900))
    b = ({"id": "ganesha"}, motion.Pose(1500, 900))
    lines = [{"start": 0, "end": 2, "speaker": "ganesha"}]
    assert shorts.crop_target([a, b], lines, 1.0, 1920) == 1500
    assert shorts.crop_target([a, b], lines, 5.0, 1920) == 900      # nobody speaking: centre of both
    assert shorts.clamp_crop(1800, 1920, 1080) == 840 and shorts.clamp_crop(100, 1920, 1080) == 0


def test_fixed_hashtags_go_first_without_duplicates():
    out = review.with_hashtags("Story.\n\n#Kathaverse #Shorts", ["#Reels", "#Shorts", "#Trending"])
    assert out.splitlines()[-1] == "#Reels #Shorts #Trending #Kathaverse"
    assert review.with_hashtags("No tags here at all", ["#Reels"]).endswith("\n\n#Reels")
    many = review.with_hashtags("x\n" + " ".join(f"#t{i}" for i in range(20)), ["#Reels"])
    assert len(many.splitlines()[-1].split()) == review.HASHTAG_LIMIT


def test_review_checks_catch_bad_shorts():
    meta = {"format": "short", "title": "A fine title here", "description": "x" * 60 + " Music: y",
            "tags": ["a"], "duration": 75.0, "resolution": [1920, 1080], "music": {"file": "m"}}
    errs = " ".join(review.checks(meta))
    assert "over 60" in errs and "not vertical" in errs


def test_episode_1_shorts_reference_real_scenes():
    ep = json.loads((KATHA / "episodes" / "ep01-ganesha-murugan-race.json").read_text())
    ids = {s["id"] for s in ep["scenes"]}
    for s in ep["shorts"]:
        assert set(s["from_scenes"]) <= ids and s["title"] and s["description"] and s["tags"]


def test_chapters_filled_from_render_timeline():
    desc = "Intro\n\n⏱️ Chapters\n0:00 Old\n\nMore text"
    out = review.with_chapters(desc, [{"scene": "a", "title": "Start"}, {"scene": "b", "title": "Middle"}],
                               [{"scene": "a", "start": 0}, {"scene": "b", "start": 75.4}])
    assert "0:00 Start\n1:15 Middle\n\nMore text" in out and "Old" not in out


def test_episode_2_is_renderable():
    ep = json.loads((KATHA / "episodes" / "ep02-ganesha-broken-tusk.json").read_text())
    m = json.loads((KATHA / "manifest.json").read_text())
    assert check(ep, m) == []
    ids = {s["id"] for s in ep["scenes"]}
    assert all(c["scene"] in ids for c in ep["chapters"])
    assert all(set(s["from_scenes"]) <= ids for s in ep["shorts"])


# --- tighter Shorts + sound effects -------------------------------------------------------
from pipeline.animate import sfx  # noqa: E402


def _items3():
    return [{"scene": {"id": "a", "sfx": ["whoosh", {"name": "snap", "at": 5.0}, "unknown noise"]},
             "start": 10.0, "duration": 20.0,
             "lines": [{"speaker": "kavi", "text": "one", "start": 11.0, "end": 13.0, "index": 0},
                       {"speaker": "kavi", "text": "two", "start": 14.0, "end": 16.0, "index": 1},
                       {"speaker": "kavi", "text": "three", "start": 20.0, "end": 25.0, "index": 2}]}]


def test_short_parts_trim_to_lines():
    parts = shorts.plan({"id": "s", "parts": [{"scene": "a", "lines": [1, 1]}]}, _items3())
    p = parts[0]
    assert p["t0"] == pytest.approx(14.0 - 10.0 - 0.35) and p["t1"] == pytest.approx(16.0 - 10.0 + 0.6)
    assert shorts.total(parts) == pytest.approx(2.95)
    lines = shorts.short_lines(parts)
    assert [l["text"] for l in lines] == ["two"] and lines[0]["start"] == pytest.approx(0.35)
    with pytest.raises(ValueError):
        shorts.plan({"id": "s", "parts": [{"scene": "a", "lines": [2, 5]}]}, _items3())


def test_sfx_cues_and_short_window(tmp_path):
    made = []
    cues = sfx.cues(_items3(), tmp_path, make=lambda r, d: made.append(r) or tmp_path / f"{r}.wav")
    assert [c["start"] for c in cues] == [10.4, 15.0] and made == [sfx.RECIPES["whoosh"], sfx.RECIPES["snap"]] or \
        [c["start"] for c in cues] == [10.4, 15.0]
    parts = shorts.plan({"id": "s", "parts": [{"scene": "a", "lines": [1, 1]}]}, _items3())
    inside = shorts.short_sfx(parts, cues)
    assert len(inside) == 1 and inside[0]["start"] == pytest.approx(15.0 - 10.0 - 3.65)   # the snap only


def test_sfx_keywords():
    assert sfx.recipe_for("temple bell x3") == "bell" and sfx.recipe_for("match strike") == "snap"
    assert sfx.recipe_for("tiger roar") == "roar" and sfx.recipe_for("violin") is None


def test_mix_includes_sound_effects():
    args = render.mix_args(10, None, [{"path": "v.mp3", "start": 1}], "o.m4a", sfx=[{"path": "fx.wav", "start": 2.5}])
    graph = args[args.index("-filter_complex") + 1]
    assert "adelay=2500|2500" in graph and "[mixfx]" in graph and "fx.wav" in args


def test_narration_can_be_split_into_lines():
    lines = timeline.scene_lines({"narration": ["First.", " ", "Second."], "dialogue": []})
    assert [l["text"] for l in lines] == ["First.", "Second."]


def test_c2pa_metadata_is_ignored():
    from pipeline.animate.assets import rasterize
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" width="10" height="10">'
           '<metadata><c2pa:manifest c2pa:id="x"><c2pa:claim>AI</c2pa:claim></c2pa:manifest></metadata>'
           '<rect width="10" height="10" fill="#f00"/></svg>')
    assert rasterize(svg).getpixel((5, 5))[:3] == (255, 0, 0)


def test_check_catches_short_line_range_past_scene_end():
    from pipeline.animate.__main__ import check
    ep = {"voices": {"narrator": {}}, "scenes": [{"id": "s1", "background": "bg", "narration": ["a", "b"]}],
          "shorts": [{"id": "sh", "parts": [{"scene": "s1", "lines": [1, 2]}]}]}
    errs = check(ep, {"backgrounds": {"bg": {}}, "characters": {}})
    assert errs == ["short sh: scene s1 has no lines 1-2"]


def test_fullbleed_short_helpers():
    rows = shorts.hook_rows("Was the crocodile REALLY a crocodile? 😮")
    assert " ".join(rows) == "Was the crocodile REALLY a crocodile? 😮" and all(len(r.split()) <= 3 for r in rows)
    assert shorts.punch(0) == pytest.approx(1 + shorts.PUNCH_ZOOM)        # moving from the first frame
    assert shorts.punch(shorts.PUNCH_SECS) == 1.0
    assert shorts.episode_no("ep26-short-1-help") == 26


def test_new_episodes_have_two_question_hook_shorts():
    for f in sorted((Path(__file__).resolve().parents[1] / "channels/kathaverse/episodes").glob("ep2[3-6]-*.json")):
        ep = json.loads(f.read_text())
        assert len(ep["shorts"]) == 2, f.name
        assert all("?" in s["hook"] for s in ep["shorts"]), f.name


def test_reframe_never_centres_on_the_gap_between_far_characters():
    from types import SimpleNamespace as P
    poses = [({"id": "a"}, P(x=300, visible=True)), ({"id": "b"}, P(x=3000, visible=True))]
    lines = [{"start": 0, "end": 2, "speaker": "narrator"}, {"start": 2, "end": 4, "speaker": "b"}]
    assert shorts.crop_target(poses, lines, 1, 3413, 1080, near=500) == 300
    assert shorts.crop_target(poses, lines, 1, 3413, 1080, near=2500) == 3000
    assert shorts.crop_target(poses, lines, 3, 3413, 1080, near=300, focus={"b": -200}) == 2800
