"""What is already on the channel, private and scheduled videos included."""
from __future__ import annotations

import json
import shutil
from pathlib import Path


def norm(s: str | None) -> str:
    return " ".join((s or "").split())


def list_videos(youtube) -> list[dict]:
    """Every upload of the signed-in channel (the owner also sees private and scheduled ones)."""
    ch = youtube.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    playlist = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        r = youtube.playlistItems().list(part="contentDetails", playlistId=playlist, maxResults=50,
                                         pageToken=page).execute()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    out = []
    for n in range(0, len(ids), 50):
        r = youtube.videos().list(part="snippet,status", id=",".join(ids[n:n + 50])).execute()
        for v in r.get("items", []):
            out.append({"id": v["id"], "title": v["snippet"]["title"], "description": v["snippet"]["description"],
                        "privacy": v["status"]["privacyStatus"],
                        "publish_at": v["status"].get("publishAt")
                        or (v["snippet"]["publishedAt"] if v["status"]["privacyStatus"] == "public" else None)})
    return out


def list_is_complete(videos: list[dict], uploaded: Path) -> bool:
    """False if most videos we know we uploaded are missing, so the list can't be trusted."""
    known = [json.loads(f.read_text()).get("video_id") for f in uploaded.glob("*/upload.json")]
    ids = {v["id"] for v in videos}
    return bool(videos) and sum(k in ids for k in known) >= len(known) / 2


def match(meta: dict, videos: list[dict]) -> dict | None:
    """The channel video made from this metadata: same title, or same description if it was retitled."""
    title, desc = norm(meta["title"][:100]), norm(meta["description"][:5000])
    return next((v for v in videos if norm(v["title"]) == title or (desc and norm(v["description"]) == desc)), None)


def adopt(folder: Path, video: dict, uploaded: Path) -> Path:
    """Record a video that is already on the channel, so that it is never uploaded again."""
    at = (video["publish_at"] or "").split(".")[0].rstrip("Z")
    rec = {"video_id": video["id"], "url": f"https://youtu.be/{video['id']}",
           "publish_at": f"{at}Z" if at else None, "uploaded_at": None, "privacy": video["privacy"],
           "note": "already on the channel; record made by pipeline.cloud"}
    (folder / "upload.json").write_text(json.dumps(rec, indent=2))
    uploaded.mkdir(parents=True, exist_ok=True)
    dest = uploaded / folder.name
    shutil.move(str(folder), str(dest))
    return dest
