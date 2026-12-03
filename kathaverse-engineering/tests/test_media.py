import json
from pathlib import Path

import pytest

from pipeline.config import load_config
from pipeline.media import captions, footage, music, providers, voice
from pipeline.media.__main__ import build
from pipeline.media.providers import Clip

ROOT = Path(__file__).resolve().parent.parent


def clip(cid, w=1080, h=1920, dur=15, provider="pexels", query="q"):
    return Clip(provider, cid, f"https://x/{cid}", "Author", "https://x/a", w, h, dur, f"https://dl/{cid}.mp4", "lic", query)


# ---------- providers ----------
class Resp:
    def __init__(self, data, status=200):
        self._d, self.status_code = data, status

    def json(self):
        return self._d


class Sess:
    def __init__(self, data, status=200):
        self.data, self.status, self.calls = data, status, []

    def get(self, url, **kw):
        self.calls.append((url, kw))
        return Resp(self.data, self.status)


def test_pexels_parses_and_picks_rendition():
    data = {"videos": [{"id": 1, "url": "https://pexels.com/v/1", "duration": 12, "user": {"name": "A", "url": "u"},
                        "video_files": [
                            {"width": 720, "height": 1280, "link": "sd", "file_type": "video/mp4"},
                            {"width": 1080, "height": 1920, "link": "hd", "file_type": "video/mp4"},
                            {"width": 2160, "height": 3840, "link": "uhd", "file_type": "video/mp4"}]}]}
    s = Sess(data)
    out = providers.search_pexels("kedarnath", "K", "portrait", 1080, session=s)
    assert out[0].download_url == "hd" and out[0].portrait
    assert s.calls[0][1]["headers"]["Authorization"] == "K"


def test_pexels_rate_limit():
    with pytest.raises(providers.ProviderError, match="rate limit"):
        providers.search_pexels("x", "K", "portrait", session=Sess({}, 429))


def test_pixabay_drops_landscape_for_shorts():
    data = {"hits": [
        {"id": 1, "pageURL": "p1", "user": "u", "user_id": 9, "duration": 10,
         "videos": {"large": {"url": "l", "width": 1920, "height": 1080}}},
        {"id": 2, "pageURL": "p2", "user": "u", "user_id": 9, "duration": 10,
         "videos": {"large": {"url": "l2", "width": 1080, "height": 1920}}}]}
    out = providers.search_pixabay("x", "K", "portrait", session=Sess(data))
    assert [c.id for c in out] == ["2"]


def test_pixabay_drops_ai_generated():
    data = {"hits": [{"id": 1, "pageURL": "p", "user": "u", "user_id": 1, "duration": 9, "tags": "mountains, ai generated",
                      "videos": {"large": {"url": "l", "width": 1080, "height": 1920}}}]}
    assert providers.search_pixabay("x", "K", "portrait", session=Sess(data)) == []


def commons_page(pid, title, lic, w=3000, h=2000, mime="image/jpeg"):
    return {"pageid": pid, "title": f"File:{title}", "imageinfo": [{
        "width": w, "height": h, "mime": mime, "url": "full", "thumburl": f"https://u/thumb/{pid}",
        "descriptionurl": f"https://commons/{pid}",
        "extmetadata": {"LicenseShortName": {"value": lic}, "Artist": {"value": "<a href='x'>Photographer</a>"}}}]}


def test_wikimedia_filters_licence_name_and_size():
    pages = {str(i): p for i, p in enumerate([
        commons_page(1, "Badrinath Temple.jpg", "CC BY 4.0"),
        commons_page(2, "Badrinath at dusk.jpg", "CC BY-SA 4.0"),        # share-alike: excluded
        commons_page(3, "Lohaghat range.jpg", "CC0"),                   # wrong place: excluded
        commons_page(4, "Badrinath small.jpg", "CC0", w=800, h=600),    # too small: excluded
        commons_page(5, "Badrinath big.jpg", "Public domain", w=5000, h=3000),
    ])}
    out = providers.search_wikimedia("Badrinath Temple", "badrinath", session=Sess({"query": {"pages": pages}}))
    # "Badrinath Temple.jpg" matches the full query, so it beats the bigger "Badrinath big.jpg"
    assert [c.id for c in out] == ["1", "5"]
    assert out[0].author == "Photographer" and out[0].kind == "photo" and out[0].download_url == "https://u/thumb/1"


# ---------- footage selection ----------
def test_real_photo_wins_and_scarce_section_gets_the_only_specific_clip():
    secs = [{"id": "hook", "duration": 4, "footage_query": ["kedarnath temple", "himalaya"]},
            {"id": "kedarnath", "duration": 8, "footage_query": ["kedarnath", "himalaya"]},
            {"id": "badrinath", "duration": 8, "footage_query": ["badrinath", "himalaya"],
             "photo_query": {"query": "Badrinath Temple", "must_contain": "badrinath"}}]
    vids = {"kedarnath temple": [clip("K", query="kedarnath temple")],
            "kedarnath": [clip("K", query="kedarnath")],
            "badrinath": [],
            "himalaya": [clip("H1", query="himalaya"), clip("H2", query="himalaya")]}
    photo = Clip("wikimedia", "P", "u", "a", "u", 3000, 2000, 0, "d", "CC0", "Badrinath Temple", kind="photo")
    chosen, _ = footage.choose_clips(secs, "short", FMT, search={"pexels": lambda q, k, o, t: vids[q]},
                                     keys={"pexels": "K"}, providers=("pexels",),
                                     photo_search=lambda q, m: [photo])
    assert chosen["badrinath"] == (photo, "real-photo")
    # Both hook and kedarnath want clip K; each has 1 specific option, so order decides; one gets
    # K and the other falls back to a generic himalaya clip, never the same clip twice.
    ids = {chosen["hook"][0].id, chosen["kedarnath"][0].id}
    assert "K" in ids and len(ids) == 2
    assert list(chosen) == ["hook", "kedarnath", "badrinath"]

FMT = {"resolution": [1080, 1920]}


def test_choose_prefers_specific_portrait_long_enough_and_no_reuse():
    secs = [{"id": "a", "duration": 8, "footage_query": ["kedarnath", "himalaya"]},
            {"id": "b", "duration": 8, "footage_query": ["kedarnath", "himalaya"]}]
    results = {("pexels", "kedarnath"): [clip("k1", query="kedarnath")],
               ("pexels", "himalaya"): [clip("h1", query="himalaya"), clip("h2", w=1920, h=1080, query="himalaya")]}
    search = {"pexels": lambda q, key, o, t: results[("pexels", q)]}
    chosen, warns = footage.choose_clips(secs, "short", FMT, search=search, keys={"pexels": "K"}, providers=("pexels",))
    assert chosen["a"][0].id == "k1" and chosen["a"][1] == "specific"
    assert chosen["b"][0].id == "h1" and chosen["b"][1] == "generic"
    assert any("generic" in w for w in warns)


def test_loose_search_hit_is_not_specific_and_foreign_clips_dropped():
    secs = [{"id": "hook", "duration": 4, "footage_query": ["kedarnath temple", "himalaya"]}]
    kyoto = Clip("pixabay", "J", "u", "a", "u", 1080, 1920, 20, "d", "l", "kedarnath temple",
                 tags="five story pagoda, buddhist temple, kyoto, japan")
    loose = Clip("pixabay", "L", "u", "a", "u", 1080, 1920, 20, "d", "l", "kedarnath temple",
                 tags="temple, bells")
    him = Clip("pixabay", "H", "u", "a", "u", 1080, 1920, 20, "d", "l", "himalaya", tags="himalaya, india, snow")
    vids = {"kedarnath temple": [kyoto, loose], "himalaya": [him]}
    chosen, _ = footage.choose_clips(secs, "short", FMT, search={"pexels": lambda q, k, o, t: vids[q]},
                                     keys={"pexels": "K"}, providers=("pexels",),
                                     prefer_tags=["india", "himalaya"], avoid_tags=["japan"])
    assert chosen["hook"] == (him, "generic")


def test_matches_query():
    c = Clip("p", "1", "u", "a", "u", 1, 1, 1, "d", "l", tags="statue, kedarnath, temple")
    assert footage.matches_query(c, "kedarnath temple")
    assert not footage.matches_query(c, "badrinath temple")


def test_choose_without_keys():
    chosen, warns = footage.choose_clips([], "short", FMT, keys={})
    assert chosen == {} and "No footage provider key" in warns[0]


def test_short_clip_warns():
    secs = [{"id": "a", "duration": 10, "footage_query": ["x"]}]
    search = {"pexels": lambda q, key, o, t: [clip("c", dur=4, query="x")]}
    _, warns = footage.choose_clips(secs, "short", FMT, search=search, keys={"pexels": "K"}, providers=("pexels",))
    assert any("needs 10" in w for w in warns)


def test_download_uses_cache(tmp_path):
    class DL:
        n = 0

        def get(self, url, stream, timeout, headers=None):
            DL.n += 1
            outer = self

            class R:
                def __enter__(s): return s
                def __exit__(s, *a): return False
                def raise_for_status(s): pass
                def iter_content(s, n): yield b"video"
            return R()

    c = clip("z")
    p1 = footage.download(c, tmp_path, session=DL(), polite_delay=0)
    p2 = footage.download(c, tmp_path, session=DL(), polite_delay=0)
    assert p1 == p2 and p1.read_bytes() == b"video" and DL.n == 1


class SeqDL:
    """Fake session returning a sequence of (status, content-type, body) responses."""
    def __init__(self, seq):
        self.seq, self.n = list(seq), 0

    def get(self, url, stream, timeout, headers=None):
        status, ctype, body = self.seq[self.n]
        self.n += 1

        class R:
            status_code = status
            headers = {"Content-Type": ctype}
            def __enter__(s): return s
            def __exit__(s, *a): return False
            def raise_for_status(s):
                if status >= 400:
                    raise RuntimeError(status)
            def iter_content(s, n): yield body
        return R()


def test_download_retries_on_429(tmp_path):
    waits = []
    s = SeqDL([(429, "text/html", b""), (200, "image/jpeg", b"jpg")])
    p = footage.download(clip("w", provider="wikimedia"), tmp_path, session=s, sleep=waits.append, polite_delay=0)
    assert p.read_bytes() == b"jpg" and len(waits) == 1


def test_download_rejects_html_error_page(tmp_path):
    with pytest.raises(providers.ProviderError, match="text/html"):
        footage.download(clip("e"), tmp_path, session=SeqDL([(200, "text/html", b"<html>")]))
    assert not list(tmp_path.glob("*.mp4"))


def test_photo_pin_selects_exact_file():
    secs = [{"id": "b", "duration": 8, "footage_query": ["x"],
             "photo_query": {"query": "Badrinath Temple", "must_contain": "badrinath", "pin": "Badrinath B.jpg"}}]
    a = Clip("wikimedia", "A", "u", "a", "u", 3000, 4000, 0, "d", "CC0", "q", kind="photo", tags="Badrinath A.jpg")
    b = Clip("wikimedia", "B", "u", "a", "u", 2000, 1500, 0, "d", "CC0", "q", kind="photo", tags="Badrinath B.jpg")
    chosen, _ = footage.choose_clips(secs, "short", FMT, keys={}, photo_search=lambda q, m: [a, b])
    assert chosen["b"][0].id == "B"


# ---------- voice + captions ----------
def test_voice_only_narrated_sections(tmp_path):
    secs = [{"id": "a", "narration": "Hello there"}, {"id": "b", "narration": ""}]
    out = voice.synthesize(secs, "v", "+0%", tmp_path, say=lambda t, p: p.write_bytes(b"x"), probe=lambda p: 1.234)
    assert out == [{"section": "a", "path": str(tmp_path / "a.mp3"), "duration": 1.23}]


def test_chunk_and_srt():
    words = [{"word": w, "start": i * 0.4, "end": i * 0.4 + 0.3} for i, w in enumerate("one two three four five six".split())]
    chunks = captions.chunk_words(words, max_words=4)
    assert [c["text"] for c in chunks] == ["one two three four", "five six"]
    srt = captions.to_srt(captions.offset(chunks, 10))
    assert "00:00:10,000 --> 00:00:11,500" in srt


class FakeWhisperModel:
    def transcribe(self, path, word_timestamps, vad_filter):
        class W:
            def __init__(s, w, a, b): s.word, s.start, s.end = w, a, b

        class S:
            words = [W(" Hi", 0.0, 0.2), W(" all", 0.25, 0.5)]
        return [S()], None


def test_align_fixes_spelling_keeps_timing():
    words = [{"word": "one", "start": 0, "end": 1}, {"word": "of", "start": 1, "end": 2},
             {"word": "12", "start": 2, "end": 3}, {"word": "Jyotilingas.", "start": 3, "end": 4}]
    out = captions.align_to_text(words, "one of 12 Jyotirlingas.")
    assert [w["word"] for w in out] == ["one", "of", "12", "Jyotirlingas."]
    assert out[3]["start"] == 3


def test_split_tokens_merge():
    class W:
        def __init__(s, w, a, b): s.word, s.start, s.end = w, a, b

    class M:
        def transcribe(self, a, word_timestamps, vad_filter):
            class S:
                words = [W(" at", 0, .2), W(" 3", .2, .4), W(",583", .4, .9), W(" metres", .9, 1.2)]
            return [S()], None
    out = captions.transcribe_words(Path("x"), model=M(), loader=lambda p: None)
    assert [w["word"] for w in out] == ["at", "3,583", "metres"]
    assert out[1]["end"] == 0.9


def test_transcribe_words_with_model():
    assert captions.transcribe_words(Path("x.mp3"), model=FakeWhisperModel(), loader=lambda p: None) == [
        {"word": "Hi", "start": 0.0, "end": 0.2}, {"word": "all", "start": 0.25, "end": 0.5}]


# ---------- music ----------
def test_music_requires_licence(tmp_path):
    (tmp_path / "calm-flute.mp3").write_bytes(b"x")
    (tmp_path / "unknown.mp3").write_bytes(b"x")
    (tmp_path / "LICENSES.md").write_text("| calm-flute.mp3 | Calm Flute | Artist | https://pixabay.com/music/1 | Pixabay |\n")
    t, w = music.pick_track(tmp_path, "vid", "calm flute")
    assert t["file"] == "calm-flute.mp3" and t["license"] == "Pixabay"
    assert any("unknown.mp3" in x for x in w)


def test_music_empty_folder(tmp_path):
    t, w = music.pick_track(tmp_path, "vid")
    assert t is None and "No music" in w[0]


# ---------- manifest ----------
def test_build_manifest_end_to_end(tmp_path):
    cfg = load_config()
    script = json.loads((ROOT / "queue/scripts/char-dham-in-60s.json").read_text())
    script["voice"] = True
    for s in script["sections"]:
        s["narration"] = f"About {s['id']}."
    n = iter(range(1000))
    search = {"pexels": lambda q, key, o, t: [clip(f"c{next(n)}", query=q)],
              "pixabay": lambda q, key, o, t: []}
    (tmp_path / "assets/music").mkdir(parents=True)
    m = build(cfg, script, root=tmp_path, search=search, keys={"pexels": "K", "pixabay": "K"},
              downloader=lambda c, d: d / f"{c.id}.mp4",
              tts=lambda text, path: path.write_bytes(b"x"),
              transcriber=lambda p, size: [{"word": "About", "start": 0.0, "end": 0.4}],
              probe=lambda p: 1.0,
              photo_search=lambda q, must: [])
    assert all(s["clip"] and s["clip"]["match"] == "specific" for s in m["sections"])
    assert len(m["narration"]) == len(script["sections"])
    assert m["captions"]["chunks"] == len(script["sections"])
    assert (tmp_path / "work/char-dham-in-60s/media.json").exists()
    assert (tmp_path / "work/char-dham-in-60s/captions.srt").read_text().startswith("1\n00:00:00,000")
    assert m["music"] is None and any("No music" in w for w in m["warnings"])


def test_music_pin(tmp_path):
    for n in ("a.mp3", "b.mp3"):
        (tmp_path / n).write_bytes(b"x")
    (tmp_path / "LICENSES.md").write_text("| a.mp3 | A | x | u | L |\n| b.mp3 | B | x | u | L |\n")
    t, w = music.pick_track(tmp_path, "vid", pin="b.mp3")
    assert t["file"] == "b.mp3" and w == []
    t, w = music.pick_track(tmp_path, "vid", pin="missing.mp3")
    assert t is not None and "Pinned track" in w[0]


def test_scaled_url_never_original():
    u = "https://upload.wikimedia.org/wikipedia/commons/4/4b/Srisailam_Temple_view_noon.jpg"
    assert providers.scaled_url(u, 1536) == ("https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/"
                                             "Srisailam_Temple_view_noon.jpg/1280px-Srisailam_Temple_view_noon.jpg")
    assert providers.scaled_url(u, 900) is None


def test_people_photos_and_excluded_titles_dropped():
    pages = {"1": commons_page(1, "Prime Minister of Bharat visits Somnath Temple.jpg", "CC0"),
             "2": commons_page(2, "Somnath Temple.jpg", "CC0"),
             "3": commons_page(3, "Surya temple, Somnath.jpg", "CC0")}
    out = providers.search_wikimedia("Somnath Temple", "somnath", session=Sess({"query": {"pages": pages}}))
    assert {c.id for c in out} == {"2", "3"}
    secs = [{"id": "a", "duration": 5, "footage_query": ["x"],
             "photo_query": {"query": "Somnath Temple", "must_contain": "somnath", "exclude": ["surya"]}}]
    chosen, _ = footage.choose_clips(secs, "short", FMT, keys={}, photo_search=lambda q, m: out)
    assert chosen["a"][0].id == "2"


def test_failed_download_falls_back_to_next_option(tmp_path):
    cfg = load_config()
    script = json.loads((ROOT / "queue/scripts/char-dham-in-60s.json").read_text())
    search = {"pexels": lambda q, key, o, t: [clip(f"{q[:4]}{i}", query=q) for i in range(3)],
              "pixabay": lambda q, key, o, t: []}
    (tmp_path / "assets/music").mkdir(parents=True)
    failed = set()

    def flaky(c, d):
        if c.id.endswith("0") and c.id not in failed:   # every first choice fails
            failed.add(c.id)
            raise RuntimeError("429")
        return d / f"{c.id}.mp4"
    m = build(cfg, script, root=tmp_path, search=search, keys={"pexels": "K", "pixabay": "K"},
              downloader=flaky, photo_search=lambda q, must: [])
    assert all(s["clip"] and s["clip"]["path"] for s in m["sections"])
    assert any("used backup" in w for w in m["warnings"])
