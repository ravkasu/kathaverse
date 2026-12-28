import fcntl
import json
from types import SimpleNamespace

import pytest

from pipeline.upload import channels, renew


class Creds:
    def to_json(self):
        return '{"refresh_token": "SECRET-VALUE"}'


@pytest.fixture
def setup(monkeypatch, tmp_path):
    (tmp_path / "data").mkdir()
    token = tmp_path / "kathaverse.token.json"
    token.write_text("old")
    monkeypatch.setattr(renew, "ROOT", tmp_path)
    monkeypatch.setattr(renew, "sign_in", lambda f: (Creds(), None))
    monkeypatch.setattr("googleapiclient.discovery.build", lambda *a, **k: None)
    monkeypatch.setattr(channels, "verify", lambda yt, expected: {"id": expected})
    sent = []
    monkeypatch.setattr(renew, "to_github", lambda text, repo: sent.append(text) or "saved")
    return tmp_path, token, sent


ARGS = ["--channel", "kathaverse", "--github", "o/r"]


def test_a_lasting_sign_in_is_saved_and_sent_without_printing_it(setup, capsys):
    root, token, sent = setup
    assert renew.main(ARGS) == 0
    assert "SECRET-VALUE" in token.read_text() and len(sent) == 1
    assert token.stat().st_mode & 0o777 == 0o600
    assert "SECRET-VALUE" not in capsys.readouterr().out + (root / "data" / "signin-result.json").read_text()


def test_a_seven_day_sign_in_is_kept_here_but_not_sent(setup, monkeypatch):
    root, token, sent = setup
    monkeypatch.setattr(renew, "sign_in", lambda f: (Creds(), 7.0))
    assert renew.main(ARGS) == 1 and not sent and "SECRET-VALUE" in token.read_text()
    assert json.loads((root / "data" / "signin-result.json").read_text())["ends_after_days"] == 7.0


def test_the_wrong_channel_changes_nothing(setup, monkeypatch):
    _, token, sent = setup

    def wrong(yt, expected):
        raise channels.WrongChannel("signed in to another channel")
    monkeypatch.setattr(channels, "verify", wrong)
    assert renew.main(ARGS) == 1 and not sent and token.read_text() == "old"


def test_it_waits_for_a_running_upload(setup, monkeypatch):
    root, token, _ = setup
    with open(root / "data" / "upload-kathaverse.lock", "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        assert renew.main(ARGS) == 1 and token.read_text() == "old"


def test_days_left():
    assert renew.days_left({"refresh_token_expires_in": 604799}) == 7.0
    assert renew.days_left({"refresh_token": "x"}) is None


def test_without_the_github_tool_it_copies_then_clears_the_clipboard(monkeypatch, capsys):
    monkeypatch.setattr(renew.shutil, "which", lambda n: None)
    calls = []
    out = renew.to_github("SECRET-VALUE", "o/r", ask=lambda q: "",
                          run=lambda cmd, **k: calls.append((cmd[0], k.get("input"))) or SimpleNamespace(returncode=0))
    assert out == "pasted" and calls[0] == ("pbcopy", "SECRET-VALUE") and calls[-1] == ("pbcopy", "")
    assert "SECRET-VALUE" not in capsys.readouterr().out
