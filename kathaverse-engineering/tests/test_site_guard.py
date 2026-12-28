"""Tests for pipeline.site_guard (never replace a full website with an empty one)."""
import subprocess

import pytest
import requests

from pipeline import site_guard


def _index(n):
    # each video is linked twice, as on the real page (nav button and card)
    return "".join(f'<a href="watch/ep{i:02}.html">x</a><a class="c" href="watch/ep{i:02}.html">y</a>'
                   for i in range(n))


@pytest.fixture
def published(monkeypatch):
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)
    monkeypatch.setattr(site_guard.subprocess, "run", run)
    return calls


@pytest.mark.parametrize("new,live,ok", [
    (55, 53, True), (53, 53, True), (52, 53, True),   # growing, unchanged, one video taken down
    (0, 53, False), (31, 53, False),                  # empty, or only the older records present
    (0, 0, False), (3, 0, True),                      # an empty build is never published
])
def test_publishes_only_when_not_much_smaller(monkeypatch, published, new, live, ok):
    monkeypatch.setattr(site_guard, "live_index", lambda: _index(live))
    monkeypatch.setattr(site_guard, "built_index", lambda ch: _index(new))
    assert site_guard.main(["kathaverse"]) == (0 if ok else 1)
    assert len(published) == (1 if ok else 0)
    if ok:
        assert published[0][1:] == ["-m", "pipeline.site.publish", "kathaverse"]


def test_nothing_published_when_live_site_unreadable(monkeypatch, published):
    def fail():
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(site_guard, "live_index", fail)
    assert site_guard.main(["kathaverse"]) == 1 and published == []


def test_dry_run_publishes_nothing(monkeypatch, published):
    monkeypatch.setattr(site_guard, "live_index", lambda: _index(5))
    monkeypatch.setattr(site_guard, "built_index", lambda ch: _index(6))
    assert site_guard.main(["kathaverse", "--dry-run"]) == 0 and published == []


def test_install_keeps_the_review_page_and_its_button(tmp_path):
    from pipeline.site import publish
    built, checkout = tmp_path / "built", tmp_path / "checkout"
    built.mkdir()
    (built / "index.html").write_text("<body>new</body>", encoding="utf-8")
    (checkout / "review").mkdir(parents=True)
    (checkout / "review" / "badge.js").write_text("x")
    (checkout / "old.html").write_text("old")
    publish.install(built, checkout)
    assert (checkout / "review" / "badge.js").exists()
    assert not (checkout / "old.html").exists()
    assert (checkout / "index.html").read_text(encoding="utf-8").count('src="review/badge.js"') == 1
