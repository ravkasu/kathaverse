import copy
import json
import subprocess
import zipfile

import pytest
from nacl.exceptions import CryptoError

from pipeline.cloud import channel, lock, pack, run
from pipeline.config import load_config
from pipeline.review import gate
from pipeline.upload import channels, uploader

TOKEN = json.dumps({"client_secret": "s3cret", "refresh_token": "r"})
QUEUE = {"enabled": True, "max_uploads_per_run": 6,
         "schedule": {"batch_time": "09:00", "per_day": {"long": 2, "short": 4}}}


class Call:
    def __init__(self, value):
        self.value = value

    def execute(self):
        return self.value

    def next_chunk(self):
        return None, self.value


class YouTube:
    """A channel whose videos are listed two to a page."""
    def __init__(self, videos=()):
        self.items, self.inserted = list(videos), []

    channels = playlistItems = videos = thumbnails = lambda self: self

    def set(self, **k):
        return Call({})

    def list(self, part, mine=None, playlistId=None, maxResults=None, pageToken=None, id=None):
        if mine:
            return Call({"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]})
        if playlistId:
            at = int(pageToken or 0)
            r = {"items": [{"contentDetails": {"videoId": v["id"]}} for v in self.items[at:at + 2]]}
            return Call(r | ({"nextPageToken": str(at + 2)} if at + 2 < len(self.items) else {}))
        return Call({"items": [v for v in self.items if v["id"] in id.split(",")]})

    def insert(self, part, body, media_body):
        v = video(f"new{len(self.inserted)}", body["snippet"]["title"], body["snippet"]["description"],
                  body["status"]["publishAt"])
        self.inserted.append(v)
        self.items.append(v)
        return Call(v)


def video(vid, title, description="", publish_at=None):
    status = {"privacyStatus": "private" if publish_at else "public"}
    if publish_at:
        status["publishAt"] = publish_at
    return {"id": vid, "status": status, "snippet": {"title": title, "description": description,
                                                     "publishedAt": "2026-12-22T03:30:05Z"}}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    cfg, _, _ = channels.for_channel(load_config(), "kathaverse")
    cfg = run.cloud_config(cfg, QUEUE)
    real = uploader.upload_one
    monkeypatch.setattr(uploader, "upload_one",
                        lambda *a, **k: real(*a, **k, media_cls=lambda *x, **y: None))
    src = tmp_path / "src"
    folders = []
    for ep in ("ep27", "ep28", "ep29"):
        for name, fmt in ((f"{ep}-story", "long"), (f"{ep}-short-1", "short"), (f"{ep}-short-2", "short")):
            f = src / name
            f.mkdir(parents=True)
            (f / "video.mp4").write_bytes(name.encode() * 50)
            meta = {"script_id": name, "episode_id": f"{ep}-story", "format": fmt, "title": f"Title {name}",
                    "description": f"About {name}", "tags": ["x"], "contains_synthetic_media": False, "checks": []}
            (f / "metadata.json").write_text(json.dumps(meta))
            (f / "script.json").write_text("{}")
            (f / "review.json").write_text(json.dumps({"video_sha256": gate.sha256(f / "video.mp4")}))
            folders.append(name)
        with zipfile.ZipFile(tmp_path / f"{ep}.zip", "w") as z:
            for p in src.glob(f"{ep}*/*"):
                z.write(p, f"{p.parent.name}/{p.name}")
    key = lock.private_key(TOKEN)
    queue = copy.deepcopy(QUEUE) | {"items": []}
    for ep in ("ep27", "ep28", "ep29"):
        data, sums = pack.bundle(tmp_path / f"{ep}.zip", [n for n in folders if n.startswith(ep)])
        (tmp_path / f"{ep}.locked").write_bytes(lock.seal(data, lock.public_hex(key)))
        queue["items"].append({"bundle": ep, "videos": sums, "approval": "yes"})
    root = tmp_path / "root"
    root.mkdir()

    def go(yt, **k):
        return run.process(root, cfg, queue, yt, key, get=lambda item, _: (tmp_path / f"{item['bundle']}.locked").read_bytes(), log=lambda *_: None, **k)
    return root, cfg, queue, go


def uploaded(root, cfg):
    return {p.parent.name for p in gate.dirs(root, cfg)["uploaded"].glob("*/upload.json")}


def test_a_bundle_opens_only_with_the_sign_in(tmp_path):
    key = lock.private_key(TOKEN)
    box = lock.seal(b"video", lock.public_hex(key))
    assert b"video" not in box
    again = json.dumps({"client_secret": "s3cret", "refresh_token": "new sign-in"})
    assert lock.unseal(box, lock.private_key(again)) == b"video"
    with pytest.raises(CryptoError):
        lock.unseal(box, lock.private_key(json.dumps({"client_secret": "other"})))
    with pytest.raises(RuntimeError):
        lock.private_key("{}")


def test_two_episodes_a_run_all_public_at_nine_then_the_next_day(setup):
    root, cfg, _, go = setup
    yt = YouTube([video("old", "Older")])
    assert len(go(yt)) == 6
    times = {v["status"]["publishAt"] for v in yt.inserted}
    assert len(times) == 1 and times.pop().endswith("T03:30:00Z")
    assert len(go(yt)) == 3 and go(yt) == []          # nothing is uploaded a second time
    assert len({v["status"]["publishAt"] for v in yt.inserted}) == 2


def test_videos_already_posted_from_the_mac_are_recorded_not_uploaded(setup):
    root, cfg, _, go = setup
    yt = YouTube([video("a", "Title ep27-story", publish_at="2026-12-26T03:30:00Z"),
                  video("b", "Renamed in Studio", "About ep27-short-1"), video("c", "Title  ep27-short-2")])
    go(yt)
    assert not [v for v in yt.inserted if "ep27" in v["snippet"]["title"]]
    rec = json.loads((gate.dirs(root, cfg)["uploaded"] / "ep27-story" / "upload.json").read_text())
    assert rec["video_id"] == "a" and rec["publish_at"] == "2026-12-26T03:30:00Z"
    assert {"ep27-story", "ep27-short-1", "ep27-short-2"} <= uploaded(root, cfg)


def test_records_are_made_for_reviewed_videos_even_when_uploads_are_off(setup, tmp_path):
    root, cfg, queue, go = setup
    queue["enabled"] = False
    folder = gate.dirs(root, cfg)["review"] / "ep27-story"
    folder.mkdir(parents=True)
    (folder / "metadata.json").write_text((tmp_path / "src" / "ep27-story" / "metadata.json").read_text())
    yt = YouTube([video("a", "Title ep27-story")])
    assert go(yt) == [] and not yt.inserted and uploaded(root, cfg) == {"ep27-story"}


def test_a_changed_video_is_refused(setup):
    _, _, queue, go = setup
    queue["items"][0]["videos"]["ep27-story"] = "0" * 64
    yt = YouTube([video("old", "Older")])
    with pytest.raises(RuntimeError, match="not the one that was approved"):
        go(yt)
    assert not yt.inserted


def test_an_episode_without_approval_is_skipped(setup):
    _, _, queue, go = setup
    queue["items"][0]["approval"] = ""
    yt = YouTube([video("old", "Older")])
    go(yt)
    assert not [v for v in yt.inserted if "ep27" in v["snippet"]["title"]]


def test_nothing_uploads_when_the_channel_list_is_incomplete(setup):
    root, cfg, _, go = setup
    with pytest.raises(RuntimeError, match="incomplete"):
        go(YouTube())
    for n in "abc":
        f = gate.dirs(root, cfg)["uploaded"] / n
        f.mkdir(parents=True)
        (f / "upload.json").write_text(json.dumps({"video_id": n}))
    with pytest.raises(RuntimeError, match="incomplete"):
        go(YouTube([video("z", "Unknown")]))


def test_without_the_secret_the_job_does_nothing(monkeypatch, capsys):
    monkeypatch.delenv("YOUTUBE_TOKEN_JSON", raising=False)
    assert run.main(["kathaverse"]) == 0
    assert "SETUP NEEDED" in capsys.readouterr().out


def test_a_stats_problem_never_fails_the_uploads(monkeypatch, tmp_path, capsys):
    from pipeline.analytics import __main__ as analytics

    def broken(argv):
        raise ValueError("no stats today")
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(analytics, "main", broken)
    run.daily_stats("kathaverse")
    assert "no stats today" in capsys.readouterr().out


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A working copy with a remote, set up for packing."""
    def git(*a, cwd=tmp_path / "work"):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True,
                              capture_output=True, text=True).stdout.strip()
    for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, "t")
    git("init", "-q", "--bare", "-b", "main", str(tmp_path / "remote"), cwd=tmp_path)
    git("clone", "-q", str(tmp_path / "remote"), str(tmp_path / "work"), cwd=tmp_path)
    home = tmp_path / "work" / "channels" / "kathaverse"
    home.mkdir(parents=True)
    (home / "cloud_key.json").write_text(json.dumps({"public_key": lock.public_hex(lock.private_key(TOKEN))}))
    (home / "cloud_queue.json").write_text(json.dumps({"standing_approval": "owner: yes", "items": []}))
    git("add", "-A")
    git("commit", "-qm", "start")
    git("push", "-q", "origin", "HEAD:main", "HEAD:mine")
    monkeypatch.setattr(pack, "ROOT", tmp_path / "work")
    return git, home / "cloud_queue.json"


def packed(tmp_path, *eps, branch="mine"):
    return pack.main(["kathaverse", *[str(tmp_path / f"{e}.zip") for e in eps], "--checked", "all", "--branch", branch])


def test_packed_episodes_can_be_fetched_and_opened_by_the_job(setup, repo, tmp_path, monkeypatch):
    git, queue = repo
    monkeypatch.setattr(pack, "PART", 700)                       # force several parts
    assert packed(tmp_path, "ep27", "ep28") == 0
    items = json.loads(queue.read_text())["items"]
    assert [i["bundle"] for i in items] == ["ep27", "ep28"] and items[0]["parts"] > 1
    assert items[0]["approval"] == "owner: yes"
    assert list(items[0]["videos"]) == ["ep27-story", "ep27-short-1", "ep27-short-2"]
    git("clone", "-q", "--depth=1", f"file://{tmp_path / 'remote'}", str(tmp_path / "job"), cwd=tmp_path)
    for item in items:
        data = lock.unseal(run.fetch(item, tmp_path / "job"), lock.private_key(TOKEN))
        assert len(run.unpack(data, item, tmp_path / "out", set())) == 3
    assert packed(tmp_path, "ep29") == 1                         # would drop ep27 and ep28 before their upload


def test_pack_refuses_without_any_approval(setup, repo, tmp_path):
    _, queue = repo
    queue.write_text(json.dumps({"standing_approval": None, "items": []}))
    assert packed(tmp_path, "ep27") == 1 and json.loads(queue.read_text())["items"] == []


def test_pack_never_replaces_main_or_unmerged_work(setup, repo, tmp_path):
    git, queue = repo
    assert packed(tmp_path, "ep27", branch="main") == 1
    git("commit", "-q", "--allow-empty", "-m", "not merged")
    git("push", "-q", "origin", "HEAD:mine")
    tip = git("rev-parse", "HEAD")
    assert packed(tmp_path, "ep27") == 1 and json.loads(queue.read_text())["items"] == []
    assert git("ls-remote", "origin", "refs/heads/mine").startswith(tip)


def test_the_review_copy_goes_once_the_video_is_uploaded(setup):
    root, cfg, _, go = setup
    copy_ = gate.dirs(root, cfg)["review"] / "ep27-story"
    copy_.mkdir(parents=True)
    go(YouTube([video("old", "Older")]))
    assert not copy_.exists() and "ep27-story" in uploaded(root, cfg)
