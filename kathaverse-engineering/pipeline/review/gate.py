"""Human review gate.

  render  -> submit() -> review/<id>/      (pipeline STOPS here)
  human moves review/<id> -> approved/<id>  (Finder drag, `mv`, or `python -m pipeline.review approve <id>`)
  upload reads ONLY approved_items(), which re-verifies the video is byte-identical to what was reviewed.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

REQUIRED = ("video.mp4", "metadata.json", "script.json", "review.json")


class GateError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dirs(root: Path, cfg: dict) -> dict[str, Path]:
    r = cfg["review"]
    return {k: root / r[f"{k}_dir"] for k in ("review", "approved", "uploaded")}


def submit(root: Path, cfg: dict, script_id: str) -> Path:
    """Copy a finished render into review/<id>/ and record its checksum."""
    work = root / cfg["paths"]["work_dir"] / script_id
    render = work / "render"
    meta_path = render / "metadata.json"
    if not (render / "video.mp4").exists() or not meta_path.exists():
        raise GateError(f"No finished render for '{script_id}': run python -m pipeline.assembly {script_id}")
    meta = json.loads(meta_path.read_text())
    if meta.get("checks"):
        raise GateError(f"Render failed its checks, fix before review: {meta['checks']}")
    d = dirs(root, cfg)
    for stage in ("approved", "uploaded"):
        if (d[stage] / script_id).exists():
            raise GateError(f"'{script_id}' is already in {stage}/; give the new version a new id")
    dest = d["review"] / script_id
    if dest.exists():
        shutil.rmtree(dest)  # resubmitting a rebuilt version replaces the pending review
    dest.mkdir(parents=True)
    for name in ("video.mp4", "thumbnail.jpg", "metadata.json"):
        if (render / name).exists():
            shutil.copy2(render / name, dest / name)
    shutil.copy2(root / cfg["paths"]["scripts_dir"] / f"{script_id}.json", dest / "script.json")
    for extra in ("contact_sheet.jpg",):
        if (work / extra).exists():
            shutil.copy2(work / extra, dest / extra)
    record = {"script_id": script_id, "submitted_at": _now(), "video_sha256": sha256(dest / "video.mp4"),
              "status": "in_review"}
    (dest / "review.json").write_text(json.dumps(record, indent=2))
    return dest


def approve(root: Path, cfg: dict, script_id: str, note: str = "") -> Path:
    """Same as dragging the folder from review/ to approved/, plus a note."""
    d = dirs(root, cfg)
    src = d["review"] / script_id
    if not src.exists():
        raise GateError(f"'{script_id}' is not in review/")
    rec = json.loads((src / "review.json").read_text())
    rec.update({"approved_at": _now(), "approval_note": note, "approved_via": "cli"})
    (src / "review.json").write_text(json.dumps(rec, indent=2))
    d["approved"].mkdir(parents=True, exist_ok=True)
    dest = d["approved"] / script_id
    shutil.move(str(src), str(dest))
    return dest


def reject(root: Path, cfg: dict, script_id: str, reason: str) -> Path:
    """Move out of review into work/<id>/rejected/ with the reason (used later by analytics)."""
    d = dirs(root, cfg)
    src = d["review"] / script_id
    if not src.exists():
        raise GateError(f"'{script_id}' is not in review/")
    rec = json.loads((src / "review.json").read_text())
    rec.update({"status": "rejected", "rejected_at": _now(), "reason": reason})
    (src / "review.json").write_text(json.dumps(rec, indent=2))
    dest = root / cfg["paths"]["work_dir"] / script_id / "rejected" / datetime.now().strftime("%Y%m%d-%H%M%S")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    log = root / "data" / "review_feedback.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a") as fh:
        fh.write(json.dumps({"script_id": script_id, "reason": reason, "at": rec["rejected_at"]}) + "\n")
    return dest


def verify(folder: Path) -> list[str]:
    """Problems that must block an upload. Empty list = safe to upload."""
    problems = [f"missing {n}" for n in REQUIRED if not (folder / n).exists()]
    if problems:
        return problems
    rec = json.loads((folder / "review.json").read_text())
    if sha256(folder / "video.mp4") != rec.get("video_sha256"):
        problems.append("video.mp4 changed after review: resubmit and review again")
    meta = json.loads((folder / "metadata.json").read_text())
    if meta.get("checks"):
        problems.append(f"render checks failed: {meta['checks']}")
    for k in ("title", "description", "tags"):
        if not meta.get(k):
            problems.append(f"metadata missing {k}")
    return problems


def approved_items(root: Path, cfg: dict) -> list[tuple[Path, list[str]]]:
    """Every folder a human moved into approved/, with any problems that block upload."""
    d = dirs(root, cfg)["approved"]
    if not d.exists():
        return []
    return [(f, verify(f)) for f in sorted(p for p in d.iterdir() if p.is_dir())]


def status(root: Path, cfg: dict) -> dict[str, list[str]]:
    out = {}
    for stage, d in dirs(root, cfg).items():
        out[stage] = sorted(p.name for p in d.iterdir() if p.is_dir()) if d.exists() else []
    return out
