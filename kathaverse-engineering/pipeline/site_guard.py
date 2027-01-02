"""Publish the website only if the new build is not much smaller than the live site.

  python -m pipeline.site_guard kathaverse             # check, then run pipeline.site.publish
  python -m pipeline.site_guard kathaverse --dry-run   # only check
  python -m pipeline.site_guard kathaverse --into ..   # GitHub job: write it, don't push

On 20 Dec 2026 a site build with no videos in it replaced the live site. This builds the
public site first, counts its video pages, and compares that with the site on GitHub. If the
new build is empty or much smaller, or the live site can't be read, nothing is published.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
LIVE_INDEX = "https://raw.githubusercontent.com/ravkasu/kathaverse/main/index.html"
LIVE_LOCK = "https://raw.githubusercontent.com/ravkasu/kathaverse/main/lock.json"   # only when the site is locked
MIN_SHARE = 0.9   # the new build must have at least this share of the live site's video pages


def video_pages(index_html: str) -> set[str]:
    return set(re.findall(r'href="(watch/[^"#?]+\.html)"', index_html))


def problem(new: int, live: int) -> str | None:
    """Why this build must not go live, or None if it is fine."""
    if new == 0:
        return "the new build has no videos"
    if new < live * MIN_SHARE:
        return f"the new build has only {new} video pages and the live site has {live}"
    return None


def live_index() -> str:
    r = requests.get(LIVE_INDEX, timeout=30)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def live_count() -> int:
    """Video pages on the live site. A locked site shows no links, so its lock.json holds the number."""
    r = requests.get(LIVE_LOCK, timeout=30)
    if r.status_code == 404:
        return len(video_pages(live_index()))
    r.raise_for_status()
    return int(r.json()["watch_pages"])


def built_index(channel: str) -> str:
    from pipeline.site import build
    return Path(build.build(channel, ROOT, public=True)).read_text(encoding="utf-8")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("channel")
    p.add_argument("--dry-run", action="store_true", help="check only, publish nothing")
    p.add_argument("--into", type=Path, help="write the site into this checkout; the caller commits it")
    a = p.parse_args(argv)
    try:
        live = live_count()
    except (requests.RequestException, KeyError, ValueError) as exc:
        print(f"SITE NOT PUBLISHED: could not read the live site to compare ({exc})")
        return 1
    new = len(video_pages(built_index(a.channel)))
    why = problem(new, live)
    if why:
        print(f"SITE NOT PUBLISHED: {why}. Check channels/{a.channel}/uploaded/ still has every "
              f"video's folder with its upload.json.")
        return 1
    print(f"Site check passed: {new} video pages (live site has {live}).")
    if a.dry_run:
        return 0
    if a.into:
        from pipeline.site import publish
        publish.install(ROOT / "site" / f"{a.channel}-public", a.into)
        return 0
    return subprocess.run([sys.executable, "-m", "pipeline.site.publish", a.channel], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
