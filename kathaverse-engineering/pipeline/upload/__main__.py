"""Upload CLI.

  python -m pipeline.upload auth            # one-time Google sign-in (opens your browser)
  python -m pipeline.upload run --dry-run   # show what would upload and when
  python -m pipeline.upload run             # upload everything in approved/
  python -m pipeline.upload run --no-publish --only <id>   # upload private, no publish time
  python -m pipeline.upload --channel kathaverse auth|run   # another channel from config.yaml
"""
from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

from pipeline.config import ROOT, load_config

from . import auth, channels, uploader


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--channel", help="key under channels: in config.yaml (default: the main channel)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth")
    sub.add_parser("thumbnails", help="retry custom thumbnails that failed (needs a phone-verified channel)")
    r = sub.add_parser("run")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--limit", type=int)
    r.add_argument("--no-browser", action="store_true", help="CI mode: never open a browser")
    r.add_argument("--only", action="append", help="upload only folders whose name starts with this (repeatable)")
    r.add_argument("--no-publish", action="store_true", help="upload as private with no publish time (publish by hand in Studio)")
    r.add_argument("--publish-time", help="override the batch publish time for this run, HH:MM local (e.g. 14:00)")
    st = sub.add_parser("set-title", help="change the title of an uploaded video (keeps description/tags/category)")
    st.add_argument("video_id"); st.add_argument("title")
    cm = sub.add_parser("comment", help="post a top-level comment on a video as the channel (pin it by hand)")
    cm.add_argument("video_id"); cm.add_argument("text")
    a = p.parse_args(argv)
    load_dotenv(ROOT / ".env")
    try:
        cfg, token_file, expected = channels.for_channel(load_config(), a.channel)
        if getattr(a, "publish_time", None):
            cfg["schedule"]["batch_time"] = a.publish_time
        if a.cmd == "auth":
            yt = auth.youtube_client(ROOT, token_file=token_file)
            try:
                ch = channels.verify(yt, expected)
            except channels.WrongChannel:
                auth.paths(ROOT, token_file)[1].unlink(missing_ok=True)   # don't keep a token for the wrong channel
                raise
            print(f"Signed in. Channel: {ch['snippet']['title']} ({ch['id']})")
            print(f"{token_file or 'token.json'} saved (gitignored).")
            return 0

        if a.cmd == "thumbnails":
            yt = auth.youtube_client(ROOT, interactive=False, token_file=token_file)
            channels.verify(yt, expected)
            print(f"{uploader.retry_thumbnails(ROOT, cfg, yt)} thumbnail(s) set.")
            return 0

        if a.cmd in ("set-title", "comment"):
            from pipeline.quota import QuotaLedger
            from . import edit
            yt = auth.youtube_client(ROOT, interactive=False, token_file=token_file)
            ch = channels.verify(yt, expected)
            ledger = QuotaLedger.from_config(cfg, ROOT)
            ledger.tag = cfg["channel"].get("key", "main")
            if a.cmd == "set-title":
                res = edit.update_title(yt, a.video_id, a.title, ledger, channel_id=ch["id"])
                print(f"Title changed on {res['video_id']} ({ch['snippet']['title']}):\n"
                      f"  was: {res['old_title']}\n  now: {res['title']}")
            else:
                res = edit.post_comment(yt, a.video_id, a.text, ledger)
                print(f"Comment {res['comment_id']} posted on {res['video_id']} as {ch['snippet']['title']} "
                      f"(pin it by hand in YouTube Studio)")
            return 0

        def factory():
            yt = auth.youtube_client(ROOT, interactive=not a.no_browser, token_file=token_file)
            channels.verify(yt, expected)
            return yt

        done = uploader.run(ROOT, cfg, factory, dry_run=a.dry_run, limit=a.limit, only=a.only,
                            no_publish=a.no_publish)
        if not a.dry_run:
            print(f"{len(done)} uploaded.")
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
