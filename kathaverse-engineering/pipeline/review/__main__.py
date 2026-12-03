"""Review gate CLI.

  python -m pipeline.review submit <id>          # render -> review/<id>/ and open the review page
  python -m pipeline.review status               # what's in review / approved / uploaded
  python -m pipeline.review approve <id> [note]  # same as moving the folder to approved/
  python -m pipeline.review reject <id> "reason" # send back; reason is logged for analytics
  python -m pipeline.review verify               # check every approved/ item is safe to upload
"""
from __future__ import annotations

import argparse
import subprocess
import sys

from pipeline.config import ROOT, load_config

from . import gate, page


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit")
    s.add_argument("id")
    s.add_argument("--no-open", action="store_true")
    sub.add_parser("status")
    a_ = sub.add_parser("approve")
    a_.add_argument("id")
    a_.add_argument("note", nargs="?", default="")
    r = sub.add_parser("reject")
    r.add_argument("id")
    r.add_argument("reason")
    sub.add_parser("verify")
    a = p.parse_args(argv)
    cfg = load_config()
    try:
        if a.cmd == "submit":
            folder = gate.submit(ROOT, cfg, a.id)
            pg = page.build(folder)
            print(f"In review: {folder.relative_to(ROOT)}/  (pipeline stops here)")
            print(f"Review page: {pg.relative_to(ROOT)}")
            print(f"Approve by moving it to approved/, or: python -m pipeline.review approve {a.id}")
            if not a.no_open:
                subprocess.run(["open", str(pg)], check=False)
        elif a.cmd == "status":
            for stage, items in gate.status(ROOT, cfg).items():
                print(f"{stage:9} {len(items):3}  {', '.join(items) if items else '-'}")
        elif a.cmd == "approve":
            print(f"Approved: {gate.approve(ROOT, cfg, a.id, a.note).relative_to(ROOT)}")
        elif a.cmd == "reject":
            print(f"Rejected, kept at: {gate.reject(ROOT, cfg, a.id, a.reason).relative_to(ROOT)}")
        elif a.cmd == "verify":
            items = gate.approved_items(ROOT, cfg)
            if not items:
                print("approved/ is empty: nothing to upload")
            bad = 0
            for folder, problems in items:
                print(f"{'OK     ' if not problems else 'BLOCKED'} {folder.name}")
                for pr in problems:
                    print(f"   - {pr}")
                bad += bool(problems)
            return 1 if bad else 0
    except gate.GateError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
