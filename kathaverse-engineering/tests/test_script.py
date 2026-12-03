import copy
import json
from pathlib import Path

import pytest

from pipeline.config import load_config
from pipeline.script.validate import check_file, rule_errors, schema_errors, total_duration, warnings

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = sorted((ROOT / "queue" / "scripts").glob("*.json"))


@pytest.fixture
def cfg():
    return load_config()


def base():
    return {
        "id": "test-video", "format": "short", "topic": "kedarnath", "hook": "Kedarnath in 40s",
        "voice": False, "status": "draft", "contains_synthetic_media": False,
        "title": "Kedarnath in 40 seconds", "tags": ["kedarnath", "temple", "india"],
        "description": "A short factual guide to Kedarnath temple, its altitude and the trek route.",
        "sources": [{"claim": "altitude", "url": "https://en.wikipedia.org/wiki/Kedarnath_Temple"}],
        "sections": [
            {"id": "a", "duration": 20, "on_screen_text": ["Kedarnath"], "footage_query": ["kedarnath"]},
            {"id": "b", "duration": 20, "on_screen_text": ["3,583 m"], "footage_query": ["himalaya"]},
        ],
    }


@pytest.mark.parametrize("path", SCRIPTS, ids=[p.name for p in SCRIPTS])
def test_queued_scripts_are_valid(path, cfg):
    errs, _ = check_file(path, cfg)
    assert errs == []


def test_valid_base(cfg):
    assert schema_errors(base()) == []
    assert rule_errors(base(), cfg) == []
    assert total_duration(base()) == 40


def test_missing_field_reported():
    s = base()
    del s["sources"]
    assert any("sources" in e for e in schema_errors(s))


def test_too_long_short(cfg):
    s = base()
    s["sections"][0]["duration"] = 90
    assert any("outside short range" in e for e in rule_errors(s, cfg))


def test_voice_requires_narration(cfg):
    s = base()
    s["voice"] = True
    s["sections"][0]["narration"] = "Welcome to Kedarnath."
    errs = rule_errors(s, cfg)
    assert any("no narration: b" in e for e in errs)


def test_filename_must_match_id(cfg):
    assert any("must be 'test-video.json'" in e for e in rule_errors(base(), cfg, "queue/scripts/other.json"))


def test_angle_brackets_rejected(cfg):
    s = base()
    s["title"] = "Kedarnath <best> temple"
    assert any("< or >" in e for e in rule_errors(s, cfg))


def test_text_too_fast_warns():
    s = base()
    s["sections"][0]["duration"] = 2
    s["sections"][0]["on_screen_text"] = ["one two three four five six seven eight nine ten"]
    assert any("too fast" in w for w in warnings(s, []))


def test_similar_title_warns():
    a, b = base(), copy.deepcopy(base())
    b["id"] = "other"
    b["title"] = "Kedarnath in 45 seconds"
    assert any("similar" in w for w in warnings(a, [b]))


def test_bad_json(tmp_path, cfg):
    p = tmp_path / "x.json"
    p.write_text("{oops")
    errs, _ = check_file(p, cfg)
    assert "not valid JSON" in errs[0]


def test_round_trip_file(tmp_path, cfg):
    p = tmp_path / "test-video.json"
    p.write_text(json.dumps(base()))
    assert check_file(p, cfg) == ([], [])
