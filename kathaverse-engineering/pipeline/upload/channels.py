"""Per-channel upload settings. The default channel uses config.yaml as is; others come from
config.yaml's `channels:` section and get their own token, folders and schedule."""
from __future__ import annotations

import copy


class WrongChannel(RuntimeError):
    pass


def for_channel(cfg: dict, key: str | None) -> tuple[dict, str | None, str | None]:
    """(config to upload with, token file, expected channel id)."""
    if not key:
        out = copy.deepcopy(cfg)
        out["channel"]["key"] = "main"
        return out, None, cfg["channel"].get("channel_id")
    chans = cfg.get("channels") or {}
    if key not in chans:
        raise RuntimeError(f"unknown channel '{key}'; known: {', '.join(chans) or 'none'}")
    ch = chans[key]
    out = copy.deepcopy(cfg)
    out["channel"] = {**cfg["channel"], "name": ch["name"], "handle": ch.get("handle"),
                      "language": ch.get("language", cfg["channel"]["language"]),
                      "channel_id": ch["channel_id"], "key": key}
    out["review"] = {**cfg["review"], "review_dir": ch["review_dir"], "approved_dir": ch["approved_dir"],
                     "uploaded_dir": ch["uploaded_dir"]}
    out["youtube"] = {**cfg["youtube"], "category_id": ch.get("category_id", cfg["youtube"]["category_id"]),
                      "made_for_kids": ch.get("made_for_kids", cfg["youtube"]["made_for_kids"])}
    out["schedule"] = {**cfg["schedule"], **ch.get("schedule", {})}
    return out, ch["token_file"], ch["channel_id"]


def verify(youtube, expected_id: str | None, ledger=None) -> dict:
    """Ask YouTube which channel this token belongs to; refuse if it isn't the expected one."""
    if ledger is not None:
        ledger.spend("channels.list")
    items = youtube.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not items:
        raise WrongChannel("this Google sign-in has no YouTube channel")
    ch = items[0]
    if expected_id and ch["id"] != expected_id:
        raise WrongChannel(f"signed in to '{ch['snippet']['title']}' ({ch['id']}), expected {expected_id}. "
                           "Run auth again and pick the right channel on Google's screen.")
    return ch
