"""Validate script JSON files: schema first, then pipeline and YouTube rules."""
from __future__ import annotations

import json
from difflib import SequenceMatcher
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "schemas" / "script.schema.json").read_text())
_validator = Draft202012Validator(SCHEMA)

TAGS_CHAR_LIMIT = 500      # YouTube: total tag characters
SIMILAR_TITLE = 0.80       # warn when a new title is this close to an existing one


def schema_errors(script: dict) -> list[str]:
    errs = []
    for e in sorted(_validator.iter_errors(script), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path) or "(root)"
        errs.append(f"{where}: {e.message}")
    return errs


def total_duration(script: dict) -> float:
    return round(sum(s["duration"] for s in script["sections"]), 2)


def rule_errors(script: dict, cfg: dict, filename: str | None = None) -> list[str]:
    errs = []
    fmt = cfg["formats"][script["format"]]
    dur = total_duration(script)
    if not fmt["min_duration"] <= dur <= fmt["max_duration"]:
        errs.append(f"total duration {dur}s is outside {script['format']} range "
                    f"{fmt['min_duration']}-{fmt['max_duration']}s")
    if filename and Path(filename).stem != script["id"]:
        errs.append(f"file name '{Path(filename).name}' must be '{script['id']}.json'")
    ids = [s["id"] for s in script["sections"]]
    if len(ids) != len(set(ids)):
        errs.append("section ids must be unique")
    if script["voice"]:
        missing = [s["id"] for s in script["sections"] if not s.get("narration", "").strip()]
        if missing:
            errs.append(f"voice is on but these sections have no narration: {', '.join(missing)}")
    tag_chars = sum(len(t) + (2 if " " in t else 0) for t in script["tags"]) + max(len(script["tags"]) - 1, 0)
    if tag_chars > TAGS_CHAR_LIMIT:
        errs.append(f"tags use {tag_chars} characters; YouTube allows {TAGS_CHAR_LIMIT}")
    if "<" in script["title"] or ">" in script["title"] or "<" in script["description"] or ">" in script["description"]:
        errs.append("title/description cannot contain < or > (YouTube rejects them)")
    return errs


def warnings(script: dict, others: list[dict]) -> list[str]:
    """Soft checks: readability and repetition across the channel."""
    out = []
    for s in script["sections"]:
        words = sum(len(t.split()) for t in s["on_screen_text"])
        # ~3 words/second is a comfortable reading pace on a phone
        if words / s["duration"] > 3.2:
            out.append(f"section '{s['id']}': {words} words in {s['duration']}s may be too fast to read")
    for o in others:
        if o.get("id") == script["id"]:
            continue
        r = SequenceMatcher(None, o.get("title", "").lower(), script["title"].lower()).ratio()
        if r >= SIMILAR_TITLE:
            out.append(f"title is {r:.0%} similar to '{o['id']}': vary it to avoid repetitive-content flags")
    return out


def check_file(path: Path, cfg: dict, others: list[dict] = ()) -> tuple[list[str], list[str]]:
    try:
        script = json.loads(Path(path).read_text())
    except json.JSONDecodeError as exc:
        return [f"not valid JSON: {exc}"], []
    errs = schema_errors(script)
    if errs:
        return errs, []
    return rule_errors(script, cfg, str(path)), warnings(script, list(others))
