"""Script queue tools.

  python -m pipeline.script validate [files...]   # default: every queue/scripts/*.json
  python -m pipeline.script show <id>              # readable preview of one script

Scripts are written by Claude Code on request (never by a paid API) into queue/scripts/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pipeline.config import ROOT, load_config

from .validate import check_file, total_duration


def _all_scripts(cfg) -> list[Path]:
    return sorted((ROOT / cfg["paths"]["scripts_dir"]).glob("*.json"))


def cmd_validate(cfg, files) -> int:
    paths = [Path(f) for f in files] or _all_scripts(cfg)
    if not paths:
        print("No scripts in queue.")
        return 0
    others = []
    for p in _all_scripts(cfg):
        try:
            others.append(json.loads(p.read_text()))
        except json.JSONDecodeError:
            pass
    bad = 0
    for p in paths:
        errs, warns = check_file(p, cfg, others)
        print(f"{'FAIL' if errs else 'OK  '} {p.name}")
        for e in errs:
            print(f"   error: {e}")
        for w in warns:
            print(f"   warning: {w}")
        bad += bool(errs)
    return 1 if bad else 0


def cmd_show(cfg, sid) -> int:
    p = ROOT / cfg["paths"]["scripts_dir"] / f"{sid}.json"
    s = json.loads(p.read_text())
    print(f"{s['title']}\n{s['format']} | {total_duration(s)}s | voice: {s['voice']} | status: {s['status']}")
    print(f"Hook: {s['hook']}\n")
    t = 0.0
    for sec in s["sections"]:
        print(f"[{t:5.1f}-{t + sec['duration']:5.1f}s] {sec.get('heading', sec['id'])}")
        for line in sec["on_screen_text"]:
            print(f"      | {line}")
        if sec.get("narration"):
            print(f"      voice: {sec['narration']}")
        print(f"      footage: {' / '.join(sec['footage_query'])}")
        t += sec["duration"]
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("files", nargs="*")
    s = sub.add_parser("show")
    s.add_argument("id")
    a = p.parse_args(argv)
    cfg = load_config()
    return cmd_validate(cfg, a.files) if a.cmd == "validate" else cmd_show(cfg, a.id)


if __name__ == "__main__":
    sys.exit(main())
