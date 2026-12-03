import pytest

from pipeline.quota import QuotaLedger
from pipeline.upload import edit


class R:
    def __init__(self, resp): self.resp = resp
    def execute(self): return self.resp


class FakeYT:
    def __init__(self, channel="UCmine"):
        self.updated, self.comments = [], []
        self.snip = {"title": "Old #shorts", "description": "desc", "tags": ["a", "b"], "categoryId": "19",
                     "defaultLanguage": "en", "channelId": channel, "thumbnails": {"x": 1}, "publishedAt": "t"}
    def videos(self):
        o = self
        class V:
            def list(self, part, id): return R({"items": [{"id": id, "snippet": dict(o.snip)}]})
            def update(self, part, body):
                o.updated.append(body); return R({"id": body["id"], "snippet": body["snippet"]})
        return V()
    def commentThreads(self):
        o = self
        class C:
            def insert(self, part, body):
                o.comments.append(body)
                return R({"id": "Ugx123", "snippet": {"topLevelComment": {"snippet": {
                    "textOriginal": body["snippet"]["topLevelComment"]["snippet"]["textOriginal"]}}}})
        return C()


@pytest.fixture
def ledger(tmp_path):
    return QuotaLedger(tmp_path / "q.json", 10000, {"videos.list": 1, "videos.update": 50,
                                                    "commentThreads.insert": 50})


def test_update_title_keeps_rest_of_snippet(ledger):
    yt = FakeYT()
    res = edit.update_title(yt, "vid1", "#viral New title", ledger, channel_id="UCmine")
    body = yt.updated[0]
    assert body["id"] == "vid1" and body["snippet"]["title"] == "#viral New title"
    assert body["snippet"]["categoryId"] == "19" and body["snippet"]["tags"] == ["a", "b"]
    assert body["snippet"]["description"] == "desc"
    assert "thumbnails" not in body["snippet"] and "channelId" not in body["snippet"]   # read-only fields
    assert res["old_title"] == "Old #shorts"
    assert ledger.used_today() == 51


def test_update_title_refuses_other_channel_and_bad_titles(ledger):
    with pytest.raises(RuntimeError, match="belongs to channel"):
        edit.update_title(FakeYT(channel="UCother"), "vid1", "x", ledger, channel_id="UCmine")
    for bad in ("", "x" * 101, "a <b>"):
        with pytest.raises(RuntimeError):
            edit.update_title(FakeYT(), "vid1", bad, ledger, channel_id="UCmine")


def test_post_comment(ledger):
    yt = FakeYT()
    res = edit.post_comment(yt, "vid1", "Which country next? 🌍", ledger)
    assert res["comment_id"] == "Ugx123"
    assert yt.comments[0]["snippet"]["videoId"] == "vid1"
    assert ledger.used_today() == 50
