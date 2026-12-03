"""Small edits to already-uploaded videos: change a title, post a top-level comment.

  python -m pipeline.upload set-title <video_id> "New title"
  python -m pipeline.upload comment <video_id> "Comment text"

videos.update replaces the whole snippet, so the current snippet is read first and only the title
changes (description, tags, category and languages are sent back as they are).
Pinning a comment is not possible through the API: do it by hand in YouTube Studio.
"""
from __future__ import annotations

KEEP = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")


def update_title(youtube, video_id: str, title: str, ledger, channel_id: str | None = None) -> dict:
    title = title.strip()
    if not title or len(title) > 100:
        raise RuntimeError(f"title must be 1-100 characters (got {len(title)})")
    if "<" in title or ">" in title:
        raise RuntimeError("YouTube titles cannot contain < or >")
    ledger.spend("videos.list")
    items = youtube.videos().list(part="snippet", id=video_id).execute().get("items", [])
    if not items:
        raise RuntimeError(f"video {video_id} not found (or not visible to this sign-in)")
    snip = items[0]["snippet"]
    if channel_id and snip.get("channelId") != channel_id:
        raise RuntimeError(f"video {video_id} belongs to channel {snip.get('channelId')}, not {channel_id}")
    body = {k: snip[k] for k in KEEP if k in snip}
    old = body["title"]
    body["title"] = title
    ledger.spend("videos.update")
    resp = youtube.videos().update(part="snippet", body={"id": video_id, "snippet": body}).execute()
    return {"video_id": video_id, "old_title": old, "title": resp["snippet"]["title"],
            "categoryId": resp["snippet"].get("categoryId")}


def post_comment(youtube, video_id: str, text: str, ledger) -> dict:
    text = text.strip()
    if not text:
        raise RuntimeError("empty comment")
    ledger.spend("commentThreads.insert")
    resp = youtube.commentThreads().insert(part="snippet", body={"snippet": {
        "videoId": video_id, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
    return {"video_id": video_id, "comment_id": resp["id"],
            "text": resp["snippet"]["topLevelComment"]["snippet"].get("textOriginal", text)}
