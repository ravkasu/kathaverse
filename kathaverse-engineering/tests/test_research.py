import json
from datetime import date, datetime, timezone

import pandas as pd
import pytest

from pipeline.config import load_config
from pipeline.quota import RESET_TZ, QuotaLedger
from pipeline.research import rank, trends, youtube
from pipeline.research.__main__ import run

NOW = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)


# ---------- YouTube source ----------
class FakeResp:
    def __init__(self, data, status=200):
        self._d, self.status_code, self.text = data, status, json.dumps(data)

    def json(self):
        return self._d


class FakeSession:
    def __init__(self, search_items, video_items, status=200):
        self.search_items, self.video_items, self.status = search_items, video_items, status
        self.calls = []

    def get(self, url, params, timeout):
        self.calls.append((url.rsplit("/", 1)[-1], params))
        if self.status != 200:
            return FakeResp({"error": {"message": "API key not valid"}}, self.status)
        if url.endswith("/search"):
            return FakeResp({"items": self.search_items})
        return FakeResp({"items": self.video_items})


def video(vid, title, views, published, duration):
    return {"id": vid, "snippet": {"title": title, "channelTitle": "Ch", "publishedAt": published},
            "statistics": {"viewCount": str(views)}, "contentDetails": {"duration": duration}}


@pytest.fixture
def ledger(tmp_path):
    return QuotaLedger(tmp_path / "q.json", 10000, {"search.list": 100, "videos.list": 1}, 0,
                       lambda: datetime(2026, 11, 24, tzinfo=RESET_TZ))


def test_parse_duration():
    assert youtube.parse_duration("PT45S") == 45
    assert youtube.parse_duration("PT7M3S") == 423
    assert youtube.parse_duration("PT1H2M") == 3720
    assert youtube.parse_duration("") == 0


def test_search_videos_ranks_and_spends_quota(ledger):
    s = FakeSession(
        [{"id": {"videoId": "a"}}, {"id": {"videoId": "b"}}],
        [video("a", "Slow", 1000, "2026-11-20T12:00:00Z", "PT50S"),
         video("b", "Fast", 50000, "2026-11-23T12:00:00Z", "PT8M")],
    )
    out = youtube.search_videos("kedarnath", "KEY", ledger, session=s, now=NOW)
    assert [v["id"] for v in out] == ["b", "a"]
    assert out[0]["views_per_day"] == 50000.0
    assert out[1]["is_short"] and not out[0]["is_short"]
    assert ledger.used_today() == 101
    assert s.calls[0][1]["publishedAfter"] == "2026-11-17T12:00:00Z"


def test_search_videos_reports_api_error(ledger):
    with pytest.raises(RuntimeError, match="API key not valid"):
        youtube.search_videos("x", "BAD", ledger, session=FakeSession([], [], status=400), now=NOW)


# ---------- Trends source ----------
class FakeTrends:
    def __init__(self, fail_with=None):
        self.fail_with, self.kw = fail_with, None

    def build_payload(self, kws, geo, timeframe):
        if self.fail_with:
            raise Exception(self.fail_with)
        self.kw = kws[0]

    def related_queries(self):
        return {self.kw: {"rising": pd.DataFrame({"query": [f"{self.kw} 2026"], "value": [250]}), "top": None}}


def test_trends_rows():
    rows, warns = trends.rising_queries(["kedarnath"], client=FakeTrends(), pause=0)
    assert rows == [{"query": "kedarnath 2026", "value": 250, "seed": "kedarnath"}]
    assert warns == []


def test_trends_429_stops_early_without_raising():
    rows, warns = trends.rising_queries(["a", "b", "c"], client=FakeTrends("Response 429"), pause=0)
    assert rows == []
    assert any("rate-limiting" in w for w in warns)
    assert len([w for w in warns if w.startswith("Trends failed")]) == 1


# ---------- Ranking ----------
def vid(q, vpd, short=True):
    return {"id": q[:3] + str(vpd), "title": f"{q} video", "channel": "c", "views": vpd * 3,
            "views_per_day": vpd, "is_short": short, "query": q}


def test_build_ideas_ranks_and_merges():
    videos = [vid("kedarnath", 90000), vid("kedarnath", 50000), vid("jyotirlinga", 2000, short=False)]
    rows = [{"query": "kedarnath", "value": 300, "seed": "kedarnath"},
            {"query": "kedarnath snowfall", "value": 5000, "seed": "kedarnath"}]
    ideas = rank.build_ideas(videos, rows)
    topics = [i["topic"] for i in ideas]
    assert topics[0] == "kedarnath"
    assert ideas[0]["sources"] == ["youtube", "trends"]
    assert "kedarnath snowfall" in topics
    jy = next(i for i in ideas if i["topic"] == "jyotirlinga")
    assert jy["suggested_format"] == "long"
    assert [i["rank"] for i in ideas] == list(range(1, len(ideas) + 1))


def test_build_ideas_skips_covered_topics():
    ideas = rank.build_ideas([vid("amarnath yatra", 100)], [], covered=["Amarnath Yatra"])
    assert ideas == []


def test_exclude_terms_drop_off_niche_queries():
    rows = [{"query": "kedarnath movie ott platform", "value": 900, "seed": "kedarnath"},
            {"query": "kedarnath songs", "value": 900, "seed": "kedarnath"},
            {"query": "kedarnath altitude", "value": 100, "seed": "kedarnath"}]
    ideas = rank.build_ideas([], rows, exclude_terms=["movie", "song", "songs"])
    assert [i["topic"] for i in ideas] == ["kedarnath altitude"]


def test_word_order_duplicates_merge():
    rows = [{"query": "helicopter booking for kedarnath", "value": 500, "seed": "kedarnath"},
            {"query": "kedarnath helicopter booking", "value": 300, "seed": "kedarnath"}]
    ideas = rank.build_ideas([], rows)
    assert len(ideas) == 1
    assert ideas[0]["rising_queries"] == ["kedarnath helicopter booking"]


def test_pick_seeds_rotates():
    seeds = list("abcdefghi")
    d1 = rank.pick_seeds(seeds, 3, date(2026, 11, 24))
    d2 = rank.pick_seeds(seeds, 3, date(2026, 11, 25))
    assert len(d1) == 3 and d1 != d2


def test_covered_topics_reads_scripts(tmp_path):
    (tmp_path / "queue/scripts").mkdir(parents=True)
    (tmp_path / "queue/scripts/x.json").write_text(json.dumps({"topic": "Kedarnath"}))
    (tmp_path / "queue/scripts/broken.json").write_text("{not json")
    assert rank.covered_topics(tmp_path, "queue/scripts", "uploaded") == ["Kedarnath"]


# ---------- End to end (mocked) ----------
def test_run_writes_ideas_file(tmp_path, monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "KEY")
    cfg = load_config()

    def fake_search(q, key, ledger, region):
        ledger.spend("search.list")
        return [vid(q, 1000)]

    def fake_trends(seeds, geo, timeframe):
        return [{"query": f"{seeds[0]} route", "value": 400, "seed": seeds[0]}], ["one warning"]

    out = run(cfg, root=tmp_path, queries=["kedarnath", "char dham yatra"],
              search_fn=fake_search, trends_fn=fake_trends)
    saved = json.loads((tmp_path / "queue/ideas.json").read_text())
    assert saved["ideas"] == out["ideas"]
    assert {i["topic"] for i in saved["ideas"]} >= {"kedarnath", "char dham yatra", "kedarnath route"}
    assert saved["quota_used_today"] == 200
    assert "one warning" in saved["warnings"]


def test_run_without_api_key_still_uses_trends(tmp_path, monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    cfg = load_config()
    out = run(cfg, root=tmp_path, queries=["kedarnath"],
              search_fn=lambda *a, **k: pytest.fail("should not search"),
              trends_fn=lambda s, geo, timeframe: ([{"query": "kedarnath trek", "value": 100, "seed": "kedarnath"}], []))
    assert out["ideas"][0]["topic"] == "kedarnath trek"
    assert any("YOUTUBE_API_KEY" in w for w in out["warnings"])


# ---------- channel analyser ----------
def test_channel_summarise():
    from pipeline.research.channel import summarise
    vids = [{"title": t, "views": v, "views_per_day": v, "duration_s": d, "is_short": d <= 180,
             "published_at": "2026-11-20", "hashtags": ["#shorts"], "tags": []}
            for t, v, d in [("Kedarnath Temple Darshan 4K", 1000, 10), ("Badrinath Temple Darshan", 800, 10),
                            ("Random sunset clip", 10, 20), ("City walk", 5, 400)]]
    s = summarise(vids)
    assert s["shorts"] == 3 and s["longs"] == 1
    assert {"temple", "darshan"} <= set(s["words_in_top_titles"])
    assert s["top_videos"][0]["title"].startswith("Kedarnath")
    assert s["videos_with_no_tags"] == 4
