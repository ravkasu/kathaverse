"""OAuth for the channel's Google account. You sign in once in a browser; token.json is reused.

No password ever passes through this code: Google's own sign-in page handles it.
"""
from __future__ import annotations

import os
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def paths(root: Path, token_file: str | None = None) -> tuple[Path, Path]:
    secret = root / os.getenv("GOOGLE_CLIENT_SECRET_FILE", "client_secret.json")
    token = root / (token_file or os.getenv("GOOGLE_TOKEN_FILE", "token.json"))
    return secret, token


def get_credentials(root: Path, interactive: bool = True, token_file: str | None = None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    secret, token = paths(root, token_file)
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if creds and creds.expired and creds.refresh_token:
        from google.auth.exceptions import RefreshError
        try:
            creds.refresh(Request())
        except RefreshError:   # expired or revoked sign-in: ask again instead of crashing
            creds = None
    if not creds or not creds.valid:
        if not interactive:
            raise RuntimeError(f"No valid {token.name}: run `python -m pipeline.upload auth` on your computer first")
        if not secret.exists():
            raise RuntimeError(f"{secret.name} not found: download it from Google Cloud (docs/SETUP_KEYS.md step 4)")
        flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
        creds = flow.run_local_server(port=0, prompt="consent",
                                      authorization_prompt_message=(
            "Opening your browser to sign in to Google.\nIf it doesn't open, copy this link into your browser:\n{url}\n"))
    token.write_text(creds.to_json())
    try:
        os.chmod(token, 0o600)
    except OSError:
        pass
    return creds


def youtube_client(root: Path, interactive: bool = True, token_file: str | None = None):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=get_credentials(root, interactive, token_file), cache_discovery=False)
