import json
from datetime import datetime, timezone

import pytest

from pipeline.config import load_config
from pipeline.quota import QuotaLedger
from pipeline.review import gate
from pipeline.upload import schedule, uploader


@pytest.fixture
def cfg():
    return load_config()


# ---------- schedule ----------
def test_next_slot_skips_taken_and_too_soon(cfg):
    now = datetime(2026, 11, 24, 6, 30, tzinfo=timezone.utc)  # 12:00 IST
    first = schedule.next_slot(cfg, "short", set(), now=now)
    assert first == "2026-11-24T07:30:00Z"                    # 13:00 IST (>= 1h lead)
    second = schedule.next_slot(cfg, "short", {first}, now=now)
    assert second == "2026-11-24T13:30:00Z"                   # 19:00 IST
    assert schedule.next_slot(cfg, "long", set(), now=now) == "2026-11-24T13:00:00Z"  # 18:30 IST


# ---------- fake YouTube client ----------
class Req:
    def __init__(self, resp): self.resp, self.calls = resp, 0
    def next_chunk(self):
        self.calls += 1
        return (None, None) if self.calls == 1 else (None, self.resp)
    def execute(self): return self.resp


class FakeYT:
    def __init__(self): self.inserted, self.thumbs = [], []
    def videos(self):
        outer = self
        class V:
            def insert(self, part, body, media_body):
                outer.inserted.append(body)
                return Req({"id": f"vid{len(outer.inserted)}", "status": {"privacyStatus": "private"}})
        return V()
    def thumbnails(self):
        outer = self
        class T:
            def set(self, videoId, media_body):
                outer.thumbs.append(videoId)
                return Req({})
        return T()


class FakeMedia:
    def __init__(self, path, mimetype, chunksize=None, resumable=False): self.path = path


def approved(root, cfg, sid, fmt="short", synthetic=False):
    render = root / "work" / sid / "render"
    render.mkdir(parents=True)
    (render / "video.mp4").write_bytes(b"v" + sid.encode())
    (render / "thumbnail.jpg").write_bytes(b"j")
    (render / "metadata.json").write_text(json.dumps({
        "script_id": sid, "format": fmt, "title": f"Title {sid}", "description": "Desc", "tags": ["a"],
        "contains_synthetic_media": synthetic, "checks": []}))
    (root / "queue/scripts").mkdir(parents=True, exist_ok=True)
    (root / f"queue/scripts/{sid}.json").write_text("{}")
    gate.submit(root, cfg, sid)
    gate.approve(root, cfg, sid)


def test_body_private_scheduled_and_disclosure(cfg):
    b = uploader.request_body({"title": "T", "description": "D", "tags": ["x"], "contains_synthetic_media": True},
                              cfg, "2026-11-25T01:30:00Z")
    assert b["status"]["privacyStatus"] == "private" and b["status"]["publishAt"] == "2026-11-25T01:30:00Z"
    assert b["status"]["containsSyntheticMedia"] is True and b["status"]["selfDeclaredMadeForKids"] is False
    assert b["snippet"]["categoryId"] == "19"


def test_run_uploads_only_approved_and_moves(tmp_path, cfg, monkeypatch):
    approved(tmp_path, cfg, "a-short")
    approved(tmp_path, cfg, "b-long", fmt="long")
    # one item still in review: must never be uploaded
    render = tmp_path / "work/c-review/render"
    render.mkdir(parents=True)
    (render / "video.mp4").write_bytes(b"c")
    (render / "metadata.json").write_text(json.dumps({"script_id": "c-review", "format": "short", "title": "t",
                                                       "description": "d", "tags": ["a"], "checks": []}))
    (tmp_path / "queue/scripts/c-review.json").write_text("{}")
    gate.submit(tmp_path, cfg, "c-review")
    yt = FakeYT()
    monkeypatch.setattr(uploader, "upload_one", _upload_with_fake_media)
    done = uploader.run(tmp_path, cfg, lambda: yt, log=lambda *a: None)
    assert len(done) == 2 and len(yt.inserted) == 2
    assert yt.thumbs == ["vid2"]                       # thumbnail only for the long video
    assert sorted(p.name for p in (tmp_path / "uploaded").iterdir()) == ["a-short", "b-long"]
    assert (tmp_path / "review/c-review").exists()     # untouched
    assert json.loads((tmp_path / "uploaded/a-short/upload.json").read_text())["video_id"] == "vid1"
    led = QuotaLedger.from_config(cfg, tmp_path)
    assert led.used_today() == 2 * 1600 + 50


_orig_upload_one = uploader.upload_one


def _upload_with_fake_media(yt, folder, cfg, ledger, slot):
    return _orig_upload_one(yt, folder, cfg, ledger, slot, media_cls=FakeMedia)


def test_tampered_video_is_blocked(tmp_path, cfg):
    approved(tmp_path, cfg, "x")
    (tmp_path / "approved/x/video.mp4").write_bytes(b"changed")
    yt = FakeYT()
    logs = []
    assert uploader.run(tmp_path, cfg, lambda: yt, log=logs.append) == []
    assert yt.inserted == [] and any("BLOCKED" in l for l in logs)


def test_quota_holds_uploads(tmp_path, cfg):
    approved(tmp_path, cfg, "q")
    led = QuotaLedger.from_config(cfg, tmp_path)
    for _ in range(6):
        led.spend("videos.insert")                     # 9,600 of 9,700 used
    yt, logs = FakeYT(), []
    assert uploader.run(tmp_path, cfg, lambda: yt, log=logs.append) == []
    assert yt.inserted == [] and any("HELD" in l for l in logs)
    assert (tmp_path / "approved/q").exists()


def test_dry_run_touches_nothing(tmp_path, cfg):
    approved(tmp_path, cfg, "d")
    logs = []
    uploader.run(tmp_path, cfg, lambda: pytest.fail("no client in dry run"), dry_run=True, log=logs.append)
    assert any("WOULD" in l for l in logs) and (tmp_path / "approved/d").exists()


# ---------- other channels (Kathaverse) ----------
from pipeline.upload import channels  # noqa: E402


def put_approved(folder, sid, fmt, episode_id=None):
    folder.mkdir(parents=True)
    (folder / "video.mp4").write_bytes(b"v" + sid.encode())
    (folder / "script.json").write_text("{}")
    (folder / "metadata.json").write_text(json.dumps({
        "script_id": sid, "episode_id": episode_id or sid, "format": fmt, "title": f"Title {sid}",
        "description": "Desc", "tags": ["a"], "contains_synthetic_media": False, "checks": []}))
    (folder / "review.json").write_text(json.dumps({"video_sha256": gate.sha256(folder / "video.mp4")}))


def test_channel_config_uses_its_own_token_folders_and_schedule(cfg):
    kc, token, cid = channels.for_channel(cfg, "kathaverse")
    assert token == "kathaverse.token.json" and cid == "UC7oa24cpD8gO5oIe1VCVKnA"
    assert kc["review"]["approved_dir"] == "channels/kathaverse/approved"
    assert kc["youtube"]["category_id"] == "1" and kc["schedule"]["batch_time"] == "09:00"
    assert kc["review"]["required"] is True and kc["quota"] == cfg["quota"]      # shared project quota
    assert cfg["review"]["approved_dir"] == "approved"                           # main config untouched
    assert channels.for_channel(cfg, None)[1] is None
    with pytest.raises(RuntimeError):
        channels.for_channel(cfg, "nope")


class ChanYT:
    def __init__(self, cid): self.cid = cid
    def channels(self):
        cid = self.cid
        class C:
            def list(self, part, mine): return Req({"items": [{"id": cid, "snippet": {"title": "X"}}]})
        return C()


def test_wrong_channel_is_refused():
    assert channels.verify(ChanYT("UC1"), "UC1")["id"] == "UC1"
    with pytest.raises(channels.WrongChannel):
        channels.verify(ChanYT("UC_other"), "UC1")


def test_short_waits_for_its_episode_and_publishes_after_it(tmp_path, cfg):
    kc, _, _ = channels.for_channel(cfg, "kathaverse")
    appr = tmp_path / kc["review"]["approved_dir"]
    put_approved(appr / "ep01-short-1", "ep01-short-1", "short", episode_id="ep01")
    logs = []
    uploader.run(tmp_path, kc, lambda: pytest.fail("no client"), dry_run=True, log=logs.append)
    assert any("HELD" in l and "ep01" in l for l in logs)             # episode not approved yet

    put_approved(appr / "ep01", "ep01", "long")
    logs = []
    uploader.run(tmp_path, kc, lambda: pytest.fail("no client"), dry_run=True, log=logs.append)
    would = [l for l in logs if l.startswith("WOULD")]
    assert would[0].startswith("WOULD   ep01 ")                       # episode planned first
    ep_slot, short_slot = (l.rsplit(" ", 1)[1] for l in would)
    assert short_slot >= ep_slot                                      # never before its episode


def test_next_slot_not_before(cfg):
    now = datetime(2026, 11, 24, 6, 30, tzinfo=timezone.utc)
    s = schedule.next_slot(cfg, "short", set(), now=now, not_before="2026-11-24T13:00:00Z")
    assert s == "2026-11-24T13:30:00Z"                                 # 19:00 IST, after the 18:30 episode


def test_batch_mode_two_episodes_and_four_shorts_per_day(cfg):
    from collections import Counter
    kc, _, _ = channels.for_channel(cfg, "kathaverse")
    kc["schedule"]["batch_time"] = "14:00"
    kc["schedule"]["per_day"] = {"long": 2, "short": 4}               # the old 2 + 4 plan, one time a day
    kc["schedule"].pop("batch_times", None)
    now = datetime(2026, 11, 25, 8, 2, tzinfo=timezone.utc)           # 13:32 IST
    counts = Counter()
    ep1 = schedule.next_batch_slot(kc, "long", counts, now=now)
    assert ep1 == "2026-11-25T08:30:00Z"                               # today 14:00 IST
    counts[(ep1, "long")] += 1
    shorts = []
    for _ in range(5):
        s = schedule.next_batch_slot(kc, "short", counts, now=now, not_before=ep1)
        counts[(s, "short")] += 1
        shorts.append(s)
    assert shorts[:4] == [ep1] * 4 and shorts[4] == "2026-11-26T08:30:00Z"   # 5th Short spills to tomorrow
    ep2 = schedule.next_batch_slot(kc, "long", counts, now=now)
    assert ep2 == ep1                                                  # 2nd episode fits today
    counts[(ep2, "long")] += 1
    assert schedule.next_batch_slot(kc, "long", counts, now=now) == "2026-11-26T08:30:00Z"
    late = datetime(2026, 11, 25, 8, 25, tzinfo=timezone.utc)         # 13:55 IST: too close, next day
    assert schedule.next_batch_slot(kc, "long", Counter(), now=late) == "2026-11-26T08:30:00Z"


def test_batch_mode_spreads_two_shorts_over_the_day(cfg):
    from collections import Counter
    kc, _, _ = channels.for_channel(cfg, "kathaverse")
    assert kc["schedule"]["per_day"] == {"long": 1, "short": 2}
    assert kc["schedule"]["batch_times"]["short"] == ["12:00", "19:00"]
    now = datetime(2026, 12, 20, 8, 5, tzinfo=timezone.utc)            # 13:35 IST
    counts = Counter()
    ep = schedule.next_batch_slot(kc, "long", counts, now=now)
    assert ep == "2026-12-21T03:30:00Z"                                # tomorrow 9:00 IST
    counts[(ep, "long")] += 1
    assert schedule.next_batch_slot(kc, "long", counts, now=now) == "2026-12-22T03:30:00Z"
    got = []
    for _ in range(3):
        s = schedule.next_batch_slot(kc, "short", counts, now=now, not_before=ep)
        counts[(s, "short")] += 1
        got.append(s)
    # 12:00 and 19:00 IST on the episode's day, then the next day's lunch slot
    assert got == ["2026-12-21T06:30:00Z", "2026-12-21T13:30:00Z", "2026-12-22T06:30:00Z"]


def test_main_channel_leaves_quota_for_kathaverse(tmp_path, cfg):
    approved(tmp_path, cfg, "travel-short")
    main_cfg, _, _ = channels.for_channel(cfg, None)
    logs = []
    # nothing waiting for Kathaverse: the travel channel may use everything
    uploader.run(tmp_path, main_cfg, lambda: None, dry_run=True, log=logs.append)
    assert any(l.startswith("WOULD") for l in logs)
    # Kathaverse has an approved video waiting: its reserve is held back
    kc, _, _ = channels.for_channel(cfg, "kathaverse")
    put_approved(tmp_path / kc["review"]["approved_dir"] / "ep09", "ep09", "long")
    led = QuotaLedger.from_config(cfg, tmp_path)
    for _ in range(2):
        led.spend("videos.insert")                                   # 3,200 used: 6,500 left
    logs = []
    uploader.run(tmp_path, main_cfg, lambda: None, dry_run=True, log=logs.append)
    assert any("HELD" in l and "travel-short" in l for l in logs)    # 6,500 left minus the Kathaverse reserve < 1,600
    # once Kathaverse has spent its share, the hold is gone
    led.tag = "kathaverse"
    for _ in range(4):
        led.spend("videos.insert")                                   # 6,400 by Kathaverse
    reserve = int(cfg["quota"]["priority"]["reserve_units"])
    assert uploader.reserved_for_priority(tmp_path, main_cfg, led) == max(0, reserve - 6400)


def test_retry_thumbnails_only_failed_ones(tmp_path, cfg):
    kc, _, _ = channels.for_channel(cfg, "kathaverse")
    up = tmp_path / kc["review"]["uploaded_dir"]
    for vid, state in (("a", "failed: 403"), ("b", "set")):
        (up / vid).mkdir(parents=True)
        (up / vid / "thumbnail.jpg").write_bytes(b"j")
        (up / vid / "upload.json").write_text(json.dumps({"video_id": f"v{vid}", "thumbnail": state}))
    yt = FakeYT()
    assert uploader.retry_thumbnails(tmp_path, kc, yt, log=lambda *a: None, media_cls=FakeMedia) == 1
    assert yt.thumbs == ["va"] and json.loads((up / "a" / "upload.json").read_text())["thumbnail"] == "set"


def test_request_body_without_publish_time_stays_private():
    cfg = load_config()
    meta = {"title": "t", "description": "d", "tags": ["a"], "contains_synthetic_media": True}
    body = uploader.request_body(meta, cfg, None)
    assert body["status"]["privacyStatus"] == "private"
    assert "publishAt" not in body["status"]
    assert uploader.request_body(meta, cfg, "2026-11-29T10:00:00Z")["status"]["publishAt"] == "2026-11-29T10:00:00Z"


def test_one_run_takes_one_days_mix(tmp_path):
    items = []
    for name, fmt in [("ep1", "long"), ("ep2", "long"), ("ep3", "long"), ("bad", "short"),
                      ("s1", "short"), ("s2", "short"), ("s3", "short")]:
        (tmp_path / name).mkdir()
        (tmp_path / name / "metadata.json").write_text(json.dumps({"format": fmt}))
        items.append((tmp_path / name, ["video changed"] if name == "bad" else []))
    picked = uploader._one_day(items, {"long": 2, "short": 2})
    assert [f.name for f, _ in picked] == ["ep1", "ep2", "bad", "s1", "s2"]


def test_second_run_at_the_same_time_uploads_nothing(tmp_path, cfg):
    held = uploader._lock(tmp_path, cfg)
    lines = []
    assert uploader.run(tmp_path, cfg, lambda: None, log=lines.append) == []
    assert "SKIPPED" in lines[0]
    held.close()
    assert uploader._lock(tmp_path, cfg)


class FlakyReq:
    """Fails with each given error in turn, then finishes."""
    def __init__(self, errors): self.errors = list(errors)
    def next_chunk(self):
        if self.errors:
            raise self.errors.pop(0)
        return None, {"id": "vid"}


def test_upload_carries_on_after_a_dropped_connection():
    waits, lines = [], []
    req = FlakyReq([TimeoutError("read timed out"), ConnectionResetError()])
    assert uploader._send(req, log=lines.append, sleep=waits.append) == {"id": "vid"}
    assert waits == [5, 10] and len(lines) == 2
    with pytest.raises(TimeoutError):
        uploader._send(FlakyReq([TimeoutError()] * 3), log=lines.append, tries=3, sleep=waits.append)
    with pytest.raises(ValueError):                       # not a network problem: no retry
        uploader._send(FlakyReq([ValueError(), None]), sleep=waits.append)
