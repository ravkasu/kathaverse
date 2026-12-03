import json
import shutil

import pytest

from pipeline.config import load_config
from pipeline.review import gate, page


@pytest.fixture
def env(tmp_path):
    cfg = load_config()
    sid = "demo-video"
    render = tmp_path / "work" / sid / "render"
    render.mkdir(parents=True)
    (render / "video.mp4").write_bytes(b"video-bytes")
    (render / "thumbnail.jpg").write_bytes(b"jpg")
    meta = {"script_id": sid, "format": "short", "title": "Demo title", "description": "Desc", "tags": ["a"],
            "contains_synthetic_media": False, "duration": 30, "resolution": [1080, 1920], "music": None,
            "warnings": ["w1"], "checks": []}
    (render / "metadata.json").write_text(json.dumps(meta))
    (tmp_path / "queue/scripts").mkdir(parents=True)
    (tmp_path / f"queue/scripts/{sid}.json").write_text(json.dumps(
        {"id": sid, "sources": [{"claim": "c", "url": "https://x"}], "notes_for_reviewer": ["n1"]}))
    return tmp_path, cfg, sid


def test_submit_copies_and_fingerprints(env):
    root, cfg, sid = env
    folder = gate.submit(root, cfg, sid)
    assert folder == root / "review" / sid
    for f in ("video.mp4", "thumbnail.jpg", "metadata.json", "script.json", "review.json"):
        assert (folder / f).exists()
    rec = json.loads((folder / "review.json").read_text())
    assert rec["video_sha256"] == gate.sha256(folder / "video.mp4") and rec["status"] == "in_review"


def test_submit_refuses_failed_checks(env):
    root, cfg, sid = env
    p = root / f"work/{sid}/render/metadata.json"
    m = json.loads(p.read_text())
    m["checks"] = ["no audio track"]
    p.write_text(json.dumps(m))
    with pytest.raises(gate.GateError, match="checks"):
        gate.submit(root, cfg, sid)


def test_review_items_are_never_uploadable(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    assert gate.approved_items(root, cfg) == []


def test_manual_move_counts_as_approval(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    (root / "approved").mkdir()
    shutil.move(str(root / "review" / sid), str(root / "approved" / sid))  # what dragging in Finder does
    items = gate.approved_items(root, cfg)
    assert [(f.name, p) for f, p in items] == [(sid, [])]


def test_cli_approve_and_status(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    gate.approve(root, cfg, sid, "looks good")
    assert gate.status(root, cfg) == {"review": [], "approved": [sid], "uploaded": []}
    rec = json.loads((root / "approved" / sid / "review.json").read_text())
    assert rec["approval_note"] == "looks good"


def test_tampered_video_blocks_upload(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    gate.approve(root, cfg, sid)
    (root / "approved" / sid / "video.mp4").write_bytes(b"different video")
    (_, problems), = gate.approved_items(root, cfg)
    assert any("changed after review" in p for p in problems)


def test_missing_files_block_upload(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    gate.approve(root, cfg, sid)
    (root / "approved" / sid / "script.json").unlink()
    (_, problems), = gate.approved_items(root, cfg)
    assert "missing script.json" in problems


def test_reject_logs_reason(env):
    root, cfg, sid = env
    gate.submit(root, cfg, sid)
    dest = gate.reject(root, cfg, sid, "Kedarnath height wrong")
    assert not (root / "review" / sid).exists() and dest.exists()
    log = (root / "data/review_feedback.jsonl").read_text()
    assert "Kedarnath height wrong" in log


def test_cannot_resubmit_uploaded_id(env):
    root, cfg, sid = env
    (root / "uploaded" / sid).mkdir(parents=True)
    with pytest.raises(gate.GateError, match="already in uploaded"):
        gate.submit(root, cfg, sid)


def test_review_page_contents(env):
    root, cfg, sid = env
    folder = gate.submit(root, cfg, sid)
    html = page.build(folder).read_text()
    for needle in ("Demo title", "video.mp4", "https://x", "n1", "w1", "approved/", "AI disclosure"):
        assert needle in html
