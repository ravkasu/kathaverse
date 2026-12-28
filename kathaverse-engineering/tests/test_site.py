"""Tests for pipeline.site (static channel website)."""
import json

from pipeline.site import build, pages
from pipeline.site.serve import parse_range

DESC = "Intro line.\n\n⏱️ Chapters\n0:00 Start here\n1:05 Next bit\n\nMore.\n\n#Reels #Kathaverse"


def test_chapters_and_clean_description():
    assert build.chapters(DESC) == [{"t": 0, "title": "Start here"}, {"t": 65, "title": "Next bit"}]
    clean = build.clean_description(DESC)
    assert "0:00" not in clean and "#Reels" not in clean and "Intro line." in clean and "More." in clean
    assert build.hashtags(DESC) == ["#Reels", "#Kathaverse"]


def test_story_follows_chapters_and_speaking_order():
    script = {"description": DESC, "scenes": [
        {"id": "a", "narration": "Once upon a time.", "dialogue": [{"speaker": "kavi", "text": "Hi!"}]},
        {"id": "b", "narration": "Later.", "narration_after": True,
         "dialogue": [{"speaker": "ganesha", "text": "Hello."}]}]}
    sections = build.story(script, [{"scene": "a", "start": 0}, {"scene": "b", "start": 70}])
    assert [s["heading"] for s in sections] == ["Start here", "Next bit"]
    assert [b["kind"] for b in sections[1]["blocks"]] == ["dialogue", "narration"]


def _video(folder, sid, fmt, episode_id):
    folder.mkdir(parents=True)
    (folder / "video.mp4").write_bytes(b"v")
    (folder / "metadata.json").write_text(json.dumps({
        "script_id": sid, "episode_id": episode_id, "format": fmt, "title": f"Title {sid}",
        "description": DESC, "tags": ["a"], "duration": 61}))
    (folder / "script.json").write_text(json.dumps({"episode": 1, "description": DESC, "moral": "Be kind.",
                                                    "scenes": [{"id": "a", "narration": "Story <b>text</b>."}],
                                                    "sources": [{"claim": "c", "url": "https://example.org"}]}))


def test_build_uses_only_approved_and_uploaded(tmp_path, monkeypatch):
    ch = tmp_path / "channels" / "kath"
    ch.mkdir(parents=True)
    (ch / "manifest.json").write_text(json.dumps({"channel": "Kath TV"}))
    _video(ch / "approved" / "ep01", "ep01", "long", "ep01")
    _video(ch / "approved" / "ep01-short", "ep01-short", "short", "ep01")
    _video(ch / "review" / "secret", "secret", "long", "secret")          # not approved: must not appear
    monkeypatch.setattr(build, "poster", lambda video, out, at=2.0: None)
    index = build.build("kath", tmp_path)
    out = index.parent
    html = index.read_text()
    assert "Title ep01" in html and "Title ep01-short" in html and "secret" not in html
    assert sorted(p.name for p in (out / "watch").iterdir()) == ["ep01-short.html", "ep01.html"]
    page = (out / "watch" / "ep01.html").read_text()
    assert "Story &lt;b&gt;text&lt;/b&gt;." in page                     # escaped
    assert "Be kind." in page and "https://example.org" in page and 'data-t="65"' in page
    assert '<a class="ep-btn on" href="../watch/ep01.html"' in page and ">Episode 1</a>" in html   # nav button
    # un-approving removes it from the site on the next build
    import shutil
    shutil.rmtree(ch / "approved" / "ep01-short")
    build.build("kath", tmp_path)
    assert not (out / "watch" / "ep01-short.html").exists() and not (out / "media" / "ep01-short.mp4").exists()


def test_parse_range():
    assert parse_range("bytes=0-99", 1000) == (0, 99)
    assert parse_range("bytes=900-", 1000) == (900, 999)
    assert parse_range("bytes=-100", 1000) == (900, 999)
    assert parse_range("bytes=0-5000", 1000) == (0, 999)
    assert parse_range("bytes=2000-", 1000) is None and parse_range("lines=1-2", 1000) is None


def test_when_label():
    assert pages.when({"stage": "approved"}) == "Coming soon on YouTube"
    assert pages.when({"stage": "uploaded", "publish_at": "2026-11-26T12:30:00Z"}) == "Published 2026-11-26"


def test_public_site_only_live_videos_with_youtube_embed(tmp_path, monkeypatch):
    ch = tmp_path / "channels" / "kath"
    ch.mkdir(parents=True)
    (ch / "manifest.json").write_text(json.dumps({"channel": "Kath TV"}))
    _video(ch / "uploaded" / "ep01", "ep01", "long", "ep01")
    (ch / "uploaded" / "ep01" / "upload.json").write_text(json.dumps(
        {"url": "https://youtu.be/AbC123", "publish_at": "2020-01-01T08:30:00Z"}))
    _video(ch / "uploaded" / "ep02", "ep02", "long", "ep02")          # scheduled in the future: hidden
    (ch / "uploaded" / "ep02" / "upload.json").write_text(json.dumps(
        {"url": "https://youtu.be/Fut999", "publish_at": "2999-01-01T08:30:00Z"}))
    _video(ch / "approved" / "ep03", "ep03", "long", "ep03")          # approved, not uploaded: hidden
    index = build.build("kath", tmp_path, public=True)
    out = index.parent
    assert sorted(p.name for p in (out / "watch").iterdir()) == ["ep01.html"]
    page = (out / "watch" / "ep01.html").read_text()
    assert "youtube-nocookie.com/embed/AbC123" in page and "Watch on YouTube" in page
    assert "privacy.html" in page and not list((out / "media").glob("*.mp4"))


def test_public_site_keeps_live_videos_after_the_video_file_is_deleted(tmp_path):
    ch = tmp_path / "channels" / "kath"
    ch.mkdir(parents=True)
    (ch / "manifest.json").write_text(json.dumps({"channel": "Kath TV"}))
    for sid, publish_at in (("ep01", "2020-01-01T03:30:00Z"), ("ep02", "2999-01-01T03:30:00Z")):
        folder = ch / "uploaded" / sid
        _video(folder, sid, "long", sid)
        (folder / "upload.json").write_text(json.dumps({"url": f"https://youtu.be/{sid}", "publish_at": publish_at}))
        (folder / "video.mp4").unlink()
    index = build.build("kath", tmp_path, tmp_path / "public", public=True)
    assert [p.name for p in (index.parent / "watch").iterdir()] == ["ep01.html"]   # live only
    index = build.build("kath", tmp_path, tmp_path / "local")                      # nothing to play locally
    assert list((index.parent / "watch").iterdir()) == []


def test_a_video_marked_hide_from_site_is_not_live():
    v = {"stage": "uploaded", "youtube": "https://youtu.be/x", "publish_at": "2026-12-26T03:30:00Z"}
    assert build.is_live(v, "2026-12-27T00:00:00Z")
    assert not build.is_live(v | {"hidden": True}, "2026-12-27T00:00:00Z")
