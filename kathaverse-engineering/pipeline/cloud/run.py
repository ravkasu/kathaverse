"""The daily GitHub job: upload what is approved and queued, then the caller commits the records.

  python -m pipeline.cloud.run kathaverse [--bundles <folder>] [--dry-run]

1. Signs in with the YOUTUBE_TOKEN_JSON secret and checks that it is the right channel.
2. Writes the public key that locks bundles (cloud_key.json).
3. Reads everything on the channel, private and scheduled videos included, and records what is
   already there. This is what stops a video from being posted twice, whoever posted it first.
4. If cloud_queue.json says "enabled": true, uploads the queued videos that are not there yet.
5. Saves the day's stats report in reports/<channel>/.
"""
from __future__ import annotations

import argparse
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

from pipeline.config import ROOT, load_config
from pipeline.review import gate
from pipeline.upload import auth, channels, uploader

from . import channel as ch
from . import lock


def cloud_config(cfg: dict, queue: dict) -> dict:
    """The queue file sets the cadence. Since June 2026 YouTube counts uploads apart from the
    10,000 units (100 uploads a day), so an upload no longer uses up the shared units."""
    out = copy.deepcopy(cfg)
    out["schedule"].pop("batch_times", None)
    out["schedule"].update(queue.get("schedule", {}))
    out["quota"]["costs"]["videos.insert"] = 1
    out["quota"]["ledger_file"] = "work/cloud_quota.json"
    return out


def fetch(bundle: str, bundles: Path | None, release: str) -> bytes:
    name = f"{bundle}.locked"
    if bundles is None:
        bundles = ROOT / "work" / "bundles"
        bundles.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gh", "release", "download", release, "--pattern", name, "--dir", str(bundles),
                        "--clobber"], check=True)
    return (bundles / name).read_bytes()


def unpack(data: bytes, item: dict, approved: Path, skip: set[str]) -> list[Path]:
    """Extract exactly the approved folders, and only if each video is the one that was approved."""
    out = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name, sha in item["videos"].items():
            if name in skip:
                continue
            if Path(name).name != name or name.startswith("."):
                raise RuntimeError(f"bad folder name {name!r}")
            dest = approved / name
            shutil.rmtree(dest, ignore_errors=True)
            dest.mkdir(parents=True)
            for info in z.infolist():
                parts = info.filename.split("/")
                if len(parts) == 2 and parts[0] == name and parts[1] and ".." not in parts:
                    (dest / parts[1]).write_bytes(z.read(info))
            if not (dest / "video.mp4").exists() or gate.sha256(dest / "video.mp4") != sha:
                shutil.rmtree(dest)
                raise RuntimeError(f"{name}: the video is not the one that was approved")
            out.append(dest)
    return out


def adopt_known(root: Path, cfg: dict, videos: list[dict], log=print) -> int:
    d = gate.dirs(root, cfg)
    n = 0
    for stage in ("review", "approved"):
        for f in sorted(d[stage].glob("*/metadata.json")) if d[stage].exists() else []:
            if (d["uploaded"] / f.parent.name).exists():
                continue
            v = ch.match(json.loads(f.read_text()), videos)
            if v:
                ch.adopt(f.parent, v, d["uploaded"])
                log(f"KNOWN   {f.parent.name} is already on the channel ({v['privacy']})")
                n += 1
    return n


def process(root: Path, cfg: dict, queue: dict, youtube, key, bundles: Path | None = None,
            dry_run: bool = False, log=print) -> list[dict]:
    d = gate.dirs(root, cfg)
    videos = ch.list_videos(youtube)
    if not ch.list_is_complete(videos, d["uploaded"]):
        raise RuntimeError("YouTube's list of the channel's videos looks incomplete; uploading nothing")
    log(f"{len(videos)} videos on the channel")
    adopt_known(root, cfg, videos, log)
    if not queue.get("enabled") and not dry_run:
        log("Uploads are switched off in cloud_queue.json")
        return []
    names: list[str] = []
    room = int(queue.get("max_uploads_per_run", 6))
    for item in queue["items"]:
        done = {n for n in item["videos"] if (d["uploaded"] / n).exists()}
        todo = [n for n in item["videos"] if n not in done]
        if not todo or not item.get("approval"):
            continue
        if len(names) + len(todo) > room:
            break                       # whole episodes only, in queue order
        for folder in unpack(lock.unseal(fetch(item["bundle"], bundles, queue["release"]), key), item,
                             d["approved"], done):
            v = ch.match(json.loads((folder / "metadata.json").read_text()), videos)
            if v:
                ch.adopt(folder, v, d["uploaded"])
                log(f"KNOWN   {folder.name} is already on the channel ({v['privacy']})")
            else:
                names.append(folder.name)
    if not names:
        log("Nothing new to upload")
        return []
    try:
        return uploader.run(root, cfg, lambda: youtube, dry_run=dry_run, only=names, log=log)
    finally:
        for name in names:                 # its record now lives in uploaded/
            if (d["uploaded"] / name / "upload.json").exists():
                shutil.rmtree(d["review"] / name, ignore_errors=True)


def daily_stats(channel_key: str) -> None:
    """Save the day's stats report once. A problem here never fails the uploads."""
    from pipeline.analytics import __main__ as analytics
    if (ROOT / "reports" / channel_key / f"{date.today().isoformat()}.md").exists():
        return
    try:
        analytics.main(["--channel", channel_key])
    except Exception as exc:
        print(f"Stats report skipped: {type(exc).__name__}: {str(exc)[:200]}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("channel")
    p.add_argument("--bundles", type=Path, help="read bundles from this folder instead of the release")
    p.add_argument("--dry-run", action="store_true", help="show what would upload and when")
    a = p.parse_args(argv)
    token = os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()
    if not token:
        print("SETUP NEEDED: the YOUTUBE_TOKEN_JSON secret isn't saved on GitHub yet. Nothing was done.")
        return 0
    home = ROOT / "channels" / a.channel
    queue = json.loads((home / "cloud_queue.json").read_text())
    cfg, token_file, expected = channels.for_channel(load_config(), a.channel)
    cfg = cloud_config(cfg, queue)
    token_path = auth.paths(ROOT, token_file)[1]
    try:
        key = lock.private_key(token)
        token_path.write_text(token)
        token_path.chmod(0o600)
        youtube = auth.youtube_client(ROOT, interactive=False, token_file=token_file)
        channels.verify(youtube, expected)
        (home / "cloud_key.json").write_text(json.dumps({"public_key": lock.public_hex(key)}, indent=2) + "\n")
        done = process(ROOT, cfg, queue, youtube, key, a.bundles, a.dry_run)
        print(f"{len(done)} uploaded.")
        daily_stats(a.channel)
    except json.JSONDecodeError:
        print("ERROR: a JSON file could not be read. If it is the YOUTUBE_TOKEN_JSON secret, save it again "
              "as the whole content of kathaverse.token.json.")
        return 1
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1
    finally:
        token_path.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
