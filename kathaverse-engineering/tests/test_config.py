import copy
from pathlib import Path

import pytest
import yaml

from pipeline.config import ConfigError, estimate_daily_quota, load_config, validate

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def cfg():
    return load_config(ROOT / "config.yaml")


def test_repo_config_loads(cfg):
    assert cfg["channel"]["niche"]
    assert cfg["review"]["required"] is True


def test_review_gate_cannot_be_disabled(cfg):
    bad = copy.deepcopy(cfg)
    bad["review"]["required"] = False
    with pytest.raises(ConfigError, match="human review"):
        validate(bad)


def test_publish_times_must_match_count(cfg):
    bad = copy.deepcopy(cfg)
    bad["schedule"]["short_publish_times"] = ["07:00"]
    with pytest.raises(ConfigError, match="exactly"):
        validate(bad)


def test_bad_time_format_rejected(cfg):
    bad = copy.deepcopy(cfg)
    bad["schedule"]["long_publish_times"] = ["25:00"]
    with pytest.raises(ConfigError, match="HH:MM"):
        validate(bad)


def test_missing_key_reported(cfg):
    bad = copy.deepcopy(cfg)
    del bad["quota"]["daily_limit"]
    with pytest.raises(ConfigError, match="quota.daily_limit"):
        validate(bad)


def test_shorts_length_capped(cfg):
    bad = copy.deepcopy(cfg)
    bad["formats"]["short"]["max_duration"] = 300
    with pytest.raises(ConfigError, match="180"):
        validate(bad)


def test_quota_estimate_math(cfg):
    plan = estimate_daily_quota(cfg)
    c = cfg["quota"]["costs"]
    s = cfg["schedule"]
    expected = (
        (s["shorts_per_day"] + s["long_per_day"]) * c["videos.insert"]
        + s["long_per_day"] * c["thumbnails.set"]
        + cfg["research"]["youtube_search_per_run"] * c["search.list"]
    )
    assert plan.units == expected


def test_over_budget_warns(cfg):
    big = copy.deepcopy(cfg)
    big["schedule"]["shorts_per_day"] = 10
    big["schedule"]["short_publish_times"] = [f"{h:02d}:00" for h in range(10)]
    plan = estimate_daily_quota(big)
    assert not plan.fits
    assert plan.warnings


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.yaml")


def test_secret_files_are_gitignored():
    ignored = (ROOT / ".gitignore").read_text()
    for name in (".env", "client_secret.json", "token.json"):
        assert name in ignored.splitlines()


def test_config_has_no_secrets():
    text = (ROOT / "config.yaml").read_text().lower()
    data = yaml.safe_load(text)
    flat = yaml.dump(data)
    for marker in ("api_key:", "password", "client_secret:"):
        assert marker not in flat
