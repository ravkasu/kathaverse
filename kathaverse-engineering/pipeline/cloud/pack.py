"""Lock approved episodes into upload bundles.

  python -m pipeline.cloud.pack kathaverse <kathaverse-epNN.zip> --checked "<what was checked>" --out <folder>

Writes <out>/epNN.locked and adds the episode to channels/<channel>/cloud_queue.json. The approval
is the owner's standing one from that file; without it, pass their words with --approval. Only pack
an episode that passed "Claude's check" in docs/CLOUD_UPLOADS.md: the job uploads exactly the
folders and checksums listed.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from pipeline.config import ROOT
from pipeline.review import gate

from . import lock

KEEP = {"video.mp4", "metadata.json", "script.json", "review.json", "timeline.json", "thumbnail.jpg"}


def bundle(source: Path, folders: list[str]) -> tuple[bytes, dict[str, str]]:
    """(zip bytes with only these folders, {folder: sha256 of its video})."""
    out, sums = io.BytesIO(), {}
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as dst:
        names = set(src.namelist())
        for folder in folders:
            missing = [n for n in gate.REQUIRED if f"{folder}/{n}" not in names]
            if missing:
                raise RuntimeError(f"{source.name}: {folder} is missing {', '.join(missing)}")
            sums[folder] = json.loads(src.read(f"{folder}/review.json"))["video_sha256"]
            for n in sorted(KEEP):
                if f"{folder}/{n}" in names:
                    dst.writestr(f"{folder}/{n}", src.read(f"{folder}/{n}"))
    return out.getvalue(), sums


def folders_in(source: Path) -> list[str]:
    """Every video folder in the zip, the episode before its Shorts."""
    with zipfile.ZipFile(source) as z:
        names = {n.split("/")[0] for n in z.namelist() if n.endswith("/video.mp4")}
    return sorted(names, key=lambda n: ("-short-" in n, n))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("channel")
    p.add_argument("zip", type=Path)
    p.add_argument("--folders", nargs="+", help="default: every video folder in the zip")
    p.add_argument("--checked", required=True, help="what was checked before queueing, in one line")
    p.add_argument("--approval", help="the owner's own words for this episode, if there is no standing approval")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    home = ROOT / "channels" / a.channel
    key_file, queue_file = home / "cloud_key.json", home / "cloud_queue.json"
    if not key_file.exists():
        print("ERROR: no cloud_key.json yet. The GitHub job writes it once the YouTube sign-in is saved there.")
        return 1
    queue = json.loads(queue_file.read_text())
    approval = a.approval or queue.get("standing_approval")
    if not approval:
        print("ERROR: the owner has not approved this: there is no standing approval, so pass --approval")
        return 1
    folders = a.folders or folders_in(a.zip)
    name = folders[0].split("-")[0]
    if any(i["bundle"] == name for i in queue["items"]):
        print(f"ERROR: {name} is already in the queue")
        return 1
    data, sums = bundle(a.zip, folders)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / f"{name}.locked").write_bytes(lock.seal(data, json.loads(key_file.read_text())["public_key"]))
    queue["items"].append({"bundle": name, "videos": sums, "approval": approval, "checked": a.checked,
                           "added_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    queue_file.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n")
    print(f"{name}.locked written, {len(sums)} videos queued")
    return 0


if __name__ == "__main__":
    sys.exit(main())
