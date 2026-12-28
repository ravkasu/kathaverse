"""Upload approved videos. Reads ONLY approved/ (via the review gate's verifier)."""
from __future__ import annotations

import fcntl
import json
import shutil
import time
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path

from pipeline.quota import QuotaExceeded, QuotaLedger
from pipeline.review import gate

from .schedule import next_batch_slot, next_slot, taken_counts, taken_slots


def request_body(meta: dict, cfg: dict, publish_at: str) -> dict:
    yt = cfg["youtube"]
    return {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": meta["tags"],
            "categoryId": yt["category_id"],
            "defaultLanguage": cfg["channel"]["language"],
            "defaultAudioLanguage": cfg["channel"]["language"],
        },
        "status": {
            "privacyStatus": "private",            # stays private until publishAt (or for good, if None)
            **({"publishAt": publish_at} if publish_at else {}),
            "selfDeclaredMadeForKids": yt["made_for_kids"],
            "containsSyntheticMedia": bool(meta["contains_synthetic_media"]),
            "embeddable": True,
        },
    }


def _send(req, log=print, tries: int = 10, sleep=time.sleep) -> dict:
    """Send a resumable upload to the end. After a dropped connection the next call asks YouTube how much
    arrived and carries on from there, so a retry never creates a second video."""
    failures = 0
    while True:
        try:
            _, resp = req.next_chunk()
            failures = 0
            if resp is not None:
                return resp
        except Exception as exc:
            status = getattr(getattr(exc, "resp", None), "status", None)
            network = isinstance(exc, (OSError, HTTPException)) or type(exc).__name__ == "ServerNotFoundError"
            if not (network or (status and int(status) >= 500)):
                raise                                 # e.g. quota or sign-in errors: retrying won't help
            failures += 1
            if failures >= tries:
                raise
            log(f"RETRY   connection problem ({type(exc).__name__}), carrying on ({failures}/{tries - 1})")
            sleep(min(60, 5 * 2 ** (failures - 1)))


def upload_one(youtube, folder: Path, cfg: dict, ledger: QuotaLedger, publish_at: str, chunk=8 * 1024 * 1024,
               media_cls=None) -> dict:
    if media_cls is None:
        from googleapiclient.http import MediaFileUpload as media_cls
    meta = json.loads((folder / "metadata.json").read_text())
    ledger.spend("videos.insert")  # reserve before the call; refuses if over budget
    media = media_cls(str(folder / "video.mp4"), mimetype="video/mp4", chunksize=chunk, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=request_body(meta, cfg, publish_at), media_body=media)
    resp = _send(req)
    vid = resp["id"]
    result = {"video_id": vid, "url": f"https://youtu.be/{vid}", "publish_at": publish_at,
              "uploaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "privacy": resp.get("status", {}).get("privacyStatus"), "thumbnail": None}
    thumb = folder / "thumbnail.jpg"
    if meta["format"] == "long" and thumb.exists():   # the API can't set thumbnails on Shorts
        try:
            ledger.spend("thumbnails.set")
            youtube.thumbnails().set(videoId=vid, media_body=media_cls(str(thumb), mimetype="image/jpeg")).execute()
            result["thumbnail"] = "set"
        except QuotaExceeded:
            result["thumbnail"] = "skipped: quota"
        except Exception as exc:  # e.g. channel not verified for custom thumbnails
            result["thumbnail"] = f"failed: {str(exc)[:200]}"
    return result


def run(root: Path, cfg: dict, youtube_factory, dry_run: bool = False, limit: int | None = None, log=print,
        only: list[str] | None = None, no_publish: bool = False) -> list[dict]:
    """no_publish: upload as private with no scheduled publish time (publish later by hand in Studio)."""
    lock = None if dry_run else _lock(root, cfg)
    if lock is False:
        log("SKIPPED another upload run for this channel is still working")
        return []
    d = gate.dirs(root, cfg)
    ledger = QuotaLedger.from_config(cfg, root)
    ledger.tag = cfg["channel"].get("key", "main")
    held_back = reserved_for_priority(root, cfg, ledger)
    if held_back:
        log(f"NOTE    {held_back} units held back today for the priority channel "
            f"'{cfg['quota']['priority']['channel']}'")
    taken = taken_slots(d["uploaded"])
    batch = bool(cfg["schedule"].get("batch_time"))
    counts = taken_counts(d["uploaded"])
    youtube = None
    done = []
    planned: dict[str, str] = {}      # episode id -> publish time (this run, incl. dry runs)
    items = gate.approved_items(root, cfg)
    if only:                          # e.g. --only ep01: upload just this episode and its Shorts
        items = [it for it in items if any(it[0].name.startswith(p) for p in only)]
    items = _episodes_first(items)
    if batch and not only:            # one day's mix per run, so waiting episodes can't crowd out the Shorts
        items = _one_day(items, cfg["schedule"]["per_day"])
    for folder, problems in items[: limit or None]:
        if problems:
            log(f"BLOCKED {folder.name}: {'; '.join(problems)}")
            continue
        meta = json.loads((folder / "metadata.json").read_text())
        parent = _parent(meta)
        not_before = None
        if parent:
            # a Short cut from an episode publishes only after its episode ("full story" must exist)
            rec = d["uploaded"] / parent / "upload.json"
            not_before = planned.get(parent) or (json.loads(rec.read_text())["publish_at"] if rec.exists() else None)
            if not not_before:
                log(f"HELD    {folder.name}: waiting for its episode '{parent}' to upload first")
                continue
        if no_publish:
            slot = None
        elif batch:
            slot = next_batch_slot(cfg, meta["format"], counts, not_before=not_before)
        else:
            slot = next_slot(cfg, meta["format"], taken, not_before=not_before)
        need = ledger.cost("videos.insert") + (ledger.cost("thumbnails.set") if meta["format"] == "long" else 0)
        if need > ledger.remaining() - held_back:
            log(f"HELD    {folder.name}: needs {need} quota units, {max(ledger.remaining() - held_back, 0)} "
                f"left today for this channel (resets 1:30 pm IST)")
            continue
        if dry_run:
            log(f"WOULD   {folder.name} -> publish {slot}")
            taken.add(slot)
            counts[(slot, meta["format"])] += 1
            planned[meta.get("script_id", folder.name)] = slot
            continue
        youtube = youtube or youtube_factory()
        log(f"UPLOAD  {folder.name} -> publish {slot} …")
        res = upload_one(youtube, folder, cfg, ledger, slot)
        (folder / "upload.json").write_text(json.dumps(res, indent=2))
        d["uploaded"].mkdir(parents=True, exist_ok=True)
        shutil.move(str(folder), str(d["uploaded"] / folder.name))
        taken.add(slot)
        counts[(slot, meta["format"])] += 1
        planned[meta.get("script_id", folder.name)] = slot
        log(f"DONE    {res['url']}  ({res['privacy']}, publishes {slot})")
        done.append(res)
    return done


def reserved_for_priority(root: Path, cfg: dict, ledger: QuotaLedger) -> int:
    """Units this channel must leave free today so the priority channel's daily batch fits.
    Only while the priority channel has approved videos waiting and hasn't spent its share yet."""
    pr = (cfg.get("quota") or {}).get("priority")
    if not pr or cfg["channel"].get("key") == pr["channel"]:
        return 0
    other = (cfg.get("channels") or {}).get(pr["channel"])
    if not other:
        return 0
    approved = root / other["approved_dir"]
    if not approved.exists() or not any(p.is_dir() for p in approved.iterdir()):
        return 0
    return max(0, int(pr["reserve_units"]) - ledger.used_by(pr["channel"]))


def _parent(meta: dict) -> str | None:
    p = meta.get("episode_id")
    return p if p and p != meta.get("script_id") else None


def _episodes_first(items: list) -> list:
    """Episodes before the Shorts cut from them, so a Short can be scheduled after its episode."""
    def is_child(item) -> bool:
        try:
            return _parent(json.loads((item[0] / "metadata.json").read_text())) is not None
        except (OSError, json.JSONDecodeError):
            return False
    return sorted(items, key=is_child)


def _lock(root: Path, cfg: dict):
    """Only one upload run per channel at a time, so two daily loops can't upload the same video twice.
    Returns the open lock file, or False if another run holds it. Released when the file is closed."""
    path = root / "data" / f"upload-{cfg['channel'].get('key', 'main')}.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "a")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        fh.close()
        return False
    return fh


def _one_day(items: list, per_day: dict) -> list:
    """The first per_day["long"] episodes and per_day["short"] Shorts (blocked folders don't use up a place)."""
    left = {"long": int(per_day["long"]), "short": int(per_day["short"])}
    out = []
    for folder, problems in items:
        if not problems:
            fmt = "short" if json.loads((folder / "metadata.json").read_text())["format"] == "short" else "long"
            if left[fmt] <= 0:
                continue
            left[fmt] -= 1
        out.append((folder, problems))
    return out


def retry_thumbnails(root: Path, cfg: dict, youtube, log=print, media_cls=None) -> int:
    """Set thumbnails that failed at upload time (e.g. before the channel was phone-verified)."""
    if media_cls is None:
        from googleapiclient.http import MediaFileUpload as media_cls
    d = gate.dirs(root, cfg)
    ledger = QuotaLedger.from_config(cfg, root)
    ledger.tag = cfg["channel"].get("key", "main")
    fixed = 0
    for rec_path in sorted(d["uploaded"].glob("*/upload.json")) if d["uploaded"].exists() else []:
        rec = json.loads(rec_path.read_text())
        thumb = rec_path.parent / "thumbnail.jpg"
        if rec.get("thumbnail") == "set" or not thumb.exists():
            continue
        try:
            ledger.spend("thumbnails.set")
            youtube.thumbnails().set(videoId=rec["video_id"],
                                     media_body=media_cls(str(thumb), mimetype="image/jpeg")).execute()
            rec["thumbnail"] = "set"
            fixed += 1
            log(f"SET     thumbnail for {rec_path.parent.name}")
        except QuotaExceeded as exc:
            log(f"HELD    {rec_path.parent.name}: {exc}")
            break
        except Exception as exc:
            rec["thumbnail"] = f"failed: {str(exc)[:200]}"
            log(f"FAILED  {rec_path.parent.name}: {str(exc)[:160]}")
        rec_path.write_text(json.dumps(rec, indent=2))
    return fixed
