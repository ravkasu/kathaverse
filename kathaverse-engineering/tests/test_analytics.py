"""Tests for pipeline.analytics (fake API clients, no network)."""
import json
from datetime import date

from pipeline.analytics import report


class Exec:
    def __init__(self, r): self.r = r
    def execute(self): return self.r


class FakeYT:
    def videos(self):
        class V:
            def list(self, part, id):
                return Exec({"items": [{"id": i, "statistics": {"viewCount": str(10 * n + 5), "likeCount": "1"},
                                        "status": {"privacyStatus": "public"}} for n, i in enumerate(id.split(","))]})
        return V()

    def channels(self):
        class C:
            def list(self, part, mine):
                return Exec({"items": [{"statistics": {"subscriberCount": "250", "viewCount": "9000", "videoCount": "4"}}]})
        return C()


class FakeYTA:
    def reports(self):
        class R:
            def query(self, **kw):
                return Exec({"rows": [["SHORTS", 120000, 900.0], ["VIDEO_ON_DEMAND", 3000, 6000.0]]})
        return R()


class BrokenYTA:
    def reports(self):
        raise RuntimeError("API disabled")


def _uploaded(tmp_path):
    for i, fmt in (("ep01", "long"), ("ep01-s1", "short"), ("ep01-s2", "short")):
        d = tmp_path / i
        d.mkdir()
        (d / "upload.json").write_text(json.dumps({"video_id": f"v{i}", "publish_at": "2026-11-25T08:30:00Z"}))
        (d / "metadata.json").write_text(json.dumps({"format": fmt, "title": f"T {i}"}))
    return tmp_path


def test_report_with_analytics(tmp_path):
    vids = report.uploaded_videos(_uploaded(tmp_path))
    stats = report.video_stats(FakeYT(), [v["video_id"] for v in vids])
    an = report.analytics_totals(FakeYTA(), date(2026, 11, 25))
    assert an == {"shorts_views_90d": 120000, "watch_hours_365d": 100.0}
    r = report.build("K", report.channel_stats(FakeYT()), vids, stats, an, date(2026, 11, 25))
    assert r["subscribers"] == 250 and r["shorts_views_90d"] == 120000 and r["n_shorts"] == 2
    md = report.markdown(r)
    assert "Shorts views, last 90 days | 120,000" in md and "Watch hours" in md and "25.0%" in md
    out = report.write(r, tmp_path / "out")
    assert out.exists() and (tmp_path / "out" / "history.csv").read_text().count("\n") == 2


def test_report_falls_back_without_analytics(tmp_path):
    vids = report.uploaded_videos(_uploaded(tmp_path))
    stats = report.video_stats(FakeYT(), [v["video_id"] for v in vids])
    an = report.analytics_totals(BrokenYTA(), date(2026, 11, 25))
    r = report.build("K", {"subscribers": 1, "views": 1, "videos": 1}, vids, stats, an, date(2026, 11, 25))
    assert r["shorts_views_90d"] == 15 + 25 and r["watch_hours_365d"] is None
    assert "Analytics API unavailable" in report.markdown(r)


def test_progress_bar():
    assert report.progress(500, 1000).endswith("50.0%") and report.progress(5000, 1000).endswith("100.0%")
