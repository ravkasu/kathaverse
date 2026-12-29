"""Lock approved episodes and put them where the GitHub job can fetch them.

  python -m pipeline.cloud.pack kathaverse <kathaverse-epNN.zip>... --checked "<what was checked>" \\
      --branch <your own working branch>

Do this last, once your work is merged to main: the branch is replaced by one commit that holds only
the locked files (never merge that commit). Then commit channels/<channel>/cloud_queue.json to main,
which starts the job. The approval is the owner's standing one from that file; without it, pass their
words with --approval. Only pack an episode that passed "Claude's check" in docs/CLOUD_UPLOADS.md.
"""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from pipeline.config import ROOT
from pipeline.review import gate

from . import lock

KEEP = {"video.mp4", "metadata.json", "script.json", "review.json", "timeline.json", "thumbnail.jpg"}
PART = 45 * 1024 * 1024        # GitHub warns above 50 MB a file and refuses 100 MB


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


def git(*args, data: bytes | None = None) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, input=data, check=True, capture_output=True).stdout.decode().strip()


def push_files(files: dict[str, bytes], branch: str) -> str:
    """Replace `branch` on GitHub with one parentless commit holding only these files. Returns its id."""
    if branch in ("main", "master"):
        raise RuntimeError("locked files never go to main: use your own working branch")
    tip = git("ls-remote", "origin", f"refs/heads/{branch}").split("\t")[0]
    if tip:                                         # only replace work that is already safe in main
        git("fetch", "-q", "origin", "main", tip)
        names = git("ls-tree", "--name-only", tip).splitlines()
        merged = subprocess.run(["git", "merge-base", "--is-ancestor", tip, "origin/main"], cwd=ROOT).returncode == 0
        if not merged and not all(".locked." in n for n in names):
            raise RuntimeError(f"{branch} has work that isn't in main yet: merge it first")
    tree = "".join(f"100644 blob {git('hash-object', '-w', '--stdin', data=body)}\t{name}\n"
                   for name, body in files.items())
    commit = git("commit-tree", git("mktree", data=tree.encode()), "-m", "Locked files for the daily upload job")
    git("push", "-q", f"--force-with-lease=refs/heads/{branch}:{tip}", "origin", f"{commit}:refs/heads/{branch}")
    return commit


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("channel")
    p.add_argument("zips", type=Path, nargs="+")
    p.add_argument("--checked", required=True, help="what was checked before queueing, in one line")
    p.add_argument("--branch", required=True, help="your own working branch, already merged to main")
    p.add_argument("--approval", help="the owner's own words for these episodes, if there is no standing approval")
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
    waiting = [i["bundle"] for i in queue["items"] if i.get("branch") == a.branch and
               any(not (home / "uploaded" / n / "upload.json").exists() for n in i["videos"])]
    if waiting:
        print(f"ERROR: {', '.join(waiting)} on {a.branch} not uploaded yet; replacing the branch would lose it")
        return 1
    public = json.loads(key_file.read_text())["public_key"]
    files, items = {}, []
    for source in a.zips:
        folders = folders_in(source)
        name = folders[0].split("-")[0]
        if any(i["bundle"] == name for i in queue["items"] + items):
            print(f"ERROR: {name} is already in the queue")
            return 1
        data, sums = bundle(source, folders)
        box = lock.seal(data, public)
        parts = [box[n:n + PART] for n in range(0, len(box), PART)]
        files |= {f"{name}.locked.{n}": part for n, part in enumerate(parts)}
        items.append({"bundle": name, "videos": sums, "parts": len(parts), "branch": a.branch,
                      "approval": approval, "checked": a.checked,
                      "added_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    try:
        commit = push_files(files, a.branch)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1
    queue["items"] += [i | {"commit": commit} for i in items]
    queue_file.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n")
    print(f"Locked and pushed: {', '.join(i['bundle'] for i in items)}. Now commit cloud_queue.json to main.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
