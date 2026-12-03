"""python -m pipeline.analytics --channel kathaverse"""
from __future__ import annotations

import argparse
import sys
from datetime import date

from dotenv import load_dotenv

from pipeline.config import ROOT, load_config
from pipeline.quota import QuotaLedger
from pipeline.upload import auth, channels

from . import report


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--channel", help="key under channels: in config.yaml (default: main channel)")
    a = p.parse_args(argv)
    load_dotenv(ROOT / ".env")
    cfg, token_file, expected = channels.for_channel(load_config(), a.channel)
    ledger = QuotaLedger.from_config(cfg, ROOT)
    ledger.tag = cfg["channel"].get("key", "main")
    creds = auth.get_credentials(ROOT, interactive=False, token_file=token_file)
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    channels.verify(yt, expected, ledger)
    yta = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
    today = date.today()
    videos = report.uploaded_videos(ROOT / cfg["review"]["uploaded_dir"])
    stats = report.video_stats(yt, [v["video_id"] for v in videos], ledger)
    r = report.build(cfg["channel"]["name"], report.channel_stats(yt, ledger), videos, stats,
                     report.analytics_totals(yta, today), today)
    out = report.write(r, ROOT / "reports" / (a.channel or "main"))
    print(report.markdown(r))
    print(f"Saved {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
