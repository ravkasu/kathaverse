"""python -m pipeline.site <channel> [--public]   e.g. python -m pipeline.site kathaverse --public

--public: only videos already live on YouTube, played through the YouTube embed -> site/<channel>-public/"""
from __future__ import annotations

import sys
from pathlib import Path

from .build import build

REPO = Path(__file__).resolve().parents[2]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 1
    out = build(argv[0], REPO, public="--public" in argv)
    print(f"Site built: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
