"""A fresh Google sign-in for a channel, then save it on GitHub for the daily job.

  python -m pipeline.upload.renew --channel kathaverse --github ravkasu/kathaverse

Started by double-clicking "Kathaverse sign-in.command" on the Mac. Unlike `auth`, it always asks
Google for a new sign-in. The old one is replaced only after the new one works for the right
channel, and Google's answer shows whether the new one ends after 7 days (app still in "Testing").
The token is never printed.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from pipeline.config import ROOT, load_config

from . import auth, channels

SECRET = "YOUTUBE_TOKEN_JSON"


def days_left(token_response: dict) -> float | None:
    """Google sends refresh_token_expires_in only for sign-ins that end, such as in Testing (7 days)."""
    seconds = token_response.get("refresh_token_expires_in")
    return round(int(seconds) / 86400, 1) if seconds else None


def upload_running(root: Path, channel: str) -> bool:
    path = root / "data" / f"upload-{channel}.lock"
    if not path.exists():
        return False
    with open(path, "a") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def sign_in(secret_file: Path):
    """(credentials, days until Google ends them or None)."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), auth.SCOPES)
    creds = flow.run_local_server(port=0, prompt="select_account consent", authorization_prompt_message=(
        "Your browser is opening. If it doesn't, open this link:\n{url}\n"),
        success_message="Signed in. You can close this tab.")
    return creds, days_left(flow.oauth2session.token)


def save(token: Path, text: str) -> None:
    tmp = token.with_name("new-" + token.name)          # also matches *.token.json in .gitignore
    tmp.touch(mode=0o600)
    tmp.write_text(text)
    tmp.replace(token)


def gh_ready(run=subprocess.run) -> bool:
    return bool(shutil.which("gh")) and run(["gh", "auth", "status"], capture_output=True).returncode == 0


def to_github(text: str, repo: str, run=subprocess.run, ask=input) -> str:
    """'saved' if the GitHub tool on this Mac could do it, else 'pasted' by the owner on GitHub's page."""
    if gh_ready(run) and run(["gh", "secret", "set", SECRET, "--repo", repo], input=text, text=True,
                             capture_output=True).returncode == 0:
        return "saved"
    run(["pbcopy"], input=text, text=True)
    run(["open", f"https://github.com/{repo}/settings/secrets/actions/new"])
    print(f"\nGitHub is opening in your browser.\n  Name:   {SECRET}\n  Secret: press Cmd+V (it is already copied)\n"
          "Then press the green 'Add secret' button.")
    ask("\nWhen that is done, press Enter here. ")
    run(["pbcopy"], input="", text=True)                 # don't leave the sign-in on the clipboard
    return "pasted"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--channel", required=True)
    p.add_argument("--github", required=True, help="owner/repo that runs the daily job")
    a = p.parse_args(argv)
    load_dotenv(ROOT / ".env")
    cfg, token_file, expected = channels.for_channel(load_config(), a.channel)
    secret_file, token = auth.paths(ROOT, token_file)
    if upload_running(ROOT, a.channel):
        print("An upload is running right now. Please try again in 10 minutes.")
        return 1
    print(f"Sign in with the Google account of {cfg['channel']['name']}.")
    creds, days = sign_in(secret_file)
    from googleapiclient.discovery import build
    try:
        ch = channels.verify(build("youtube", "v3", credentials=creds, cache_discovery=False), expected)
    except channels.WrongChannel as exc:
        print(f"\nNot saved: {exc}")
        return 1
    text = creds.to_json()
    save(token, text)
    result = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "channel": ch["id"],
              "ends_after_days": days, "github": "not saved"}
    note = ROOT / "data" / "signin-result.json"
    note.write_text(json.dumps(result, indent=2))
    if days:
        print(f"\nSigned in, but Google will end it after {days:g} days: the app is still in Testing.\n"
              "It was not sent to GitHub. Please tell Claude.")
        return 1
    result["github"] = to_github(text, a.github)
    note.write_text(json.dumps(result, indent=2))
    print("\nAll done. You can close this window and tell Claude: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
