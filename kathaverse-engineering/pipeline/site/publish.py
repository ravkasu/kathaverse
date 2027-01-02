"""Publish the public channel website to GitHub Pages.

  python -m pipeline.site.publish kathaverse      # -> https://ravkasu.github.io/kathaverse/

Builds the public site (only videos already live on YouTube, played through the YouTube embed),
adds the privacy policy and terms pages from docs/public-site, and pushes to the Pages repo.
Does nothing if nothing changed.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from .build import build
from .lock_site import lock

REPO = Path(__file__).resolve().parents[2]
PAGES_REPO = {"kathaverse": "https://github.com/ravkasu/kathaverse.git"}
LEGAL = ("privacy.html", "terms.html", "logo.png")
# The whole site opens only with the owner's passcode (their choice, 2 Jan 2027). The legal pages stay open:
# the Google sign-in project points to them. To open the site to everyone again, set LOCKED = False.
LOCKED = True
NOT_LOCKED = (*LEGAL, "kathaverse-engineering")


def git(*args, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def install(built: Path, checkout: Path) -> None:
    """Replace the website files at the top of the repo; leave git, workflows, the pipeline and the
    owner's review page (review/) alone."""
    locked = {p.relative_to(checkout): p.read_bytes() for p in checkout.rglob("*.enc")
              if not {".git", "review", "kathaverse-engineering"} & set(p.relative_to(checkout).parts)}
    for item in checkout.iterdir():
        if item.name in (".git", ".github", "kathaverse-engineering", "README.md", "review"):
            continue
        shutil.rmtree(item) if item.is_dir() else item.unlink()
    shutil.copytree(built, checkout, dirs_exist_ok=True)
    for name in LEGAL:
        shutil.copy2(REPO / "docs" / "public-site" / name, checkout / name)
    (checkout / ".nojekyll").touch()
    front = checkout / "index.html"
    if (checkout / "review" / "badge.js").exists():       # front page button to the review page
        html = front.read_text(encoding="utf-8")
        front.write_text(html.replace("</body>", '<script src="review/badge.js"></script>\n</body>', 1), encoding="utf-8")
    if LOCKED:
        for rel, data in locked.items():                  # unchanged files keep their locked copy
            if (checkout / rel).with_suffix("").exists():
                (checkout / rel).write_bytes(data)
        lock(checkout, NOT_LOCKED)


def publish(channel: str) -> str:
    built = build(channel, REPO, public=True).parent
    checkout = REPO / "work" / "site-deploy" / channel
    if not (checkout / ".git").exists():
        checkout.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", PAGES_REPO[channel], str(checkout)], check=True)
    else:
        git("pull", "-q", "--ff-only", cwd=checkout)
    install(built, checkout)
    git("add", "-A", cwd=checkout)
    if not git("status", "--porcelain", cwd=checkout).strip():
        return "No changes; site already up to date."
    git("-c", "user.name=ravkasu", "-c", f"user.email={git('config', 'user.email', cwd=REPO).strip()}",
        "commit", "-q", "-m", "Update site with the latest live videos\n\n"
        "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", cwd=checkout)
    git("push", "-q", "origin", "main", cwd=checkout)
    return "Published."


if __name__ == "__main__":
    ch = sys.argv[1] if len(sys.argv) > 1 else "kathaverse"
    print(publish(ch), "https://ravkasu.github.io/kathaverse/")
