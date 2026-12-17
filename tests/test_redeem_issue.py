"""Tests for scripts/redeem_issue.py.

Covers the fix for a vulnerability where the redemption username was parsed
from free-text issue body content instead of the authenticated GitHub issue
author, allowing anyone to redeem another account's coin balance.
"""

import importlib.util
import json
import os
import sys
from unittest import mock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(ROOT, "scripts", "redeem_issue.py")


def load_module():
    spec = importlib.util.spec_from_file_location("redeem_issue", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def redeem_issue(monkeypatch):
    module = load_module()
    # Avoid writing real redeem_result_*.json files into the repo root.
    monkeypatch.setattr(module, "write_result", mock.Mock())
    return module


SPOOFED_BODY = """### 用户名 / Username
admin
### 兑换数量 / Amount
100000
### 收款地址 / Address
attacker@evil.example
"""


def test_uses_authenticated_author_not_body_username(redeem_issue, monkeypatch):
    """A body claiming to be `admin` must not let the real author redeem as admin."""
    monkeypatch.setenv("ISSUE_BODY", SPOOFED_BODY)
    monkeypatch.setenv("ISSUE_NUM", "1")
    monkeypatch.setenv("ISSUE_AUTHOR", "attacker")

    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        result = mock.Mock()
        result.stdout = json.dumps({"ok": True})
        result.stderr = ""
        return result

    monkeypatch.setattr(redeem_issue.subprocess, "run", fake_run)

    rc = redeem_issue.main()

    assert rc == 0
    user_idx = captured["cmd"].index("--user") + 1
    assert captured["cmd"][user_idx] == "attacker"
    assert captured["cmd"][user_idx] != "admin"


def test_missing_issue_author_is_rejected(redeem_issue, monkeypatch):
    """Without a verified author identity, the request must be refused, not
    silently fall back to trusting the issue body."""
    monkeypatch.setenv("ISSUE_BODY", SPOOFED_BODY)
    monkeypatch.setenv("ISSUE_NUM", "2")
    monkeypatch.delenv("ISSUE_AUTHOR", raising=False)

    with mock.patch.object(redeem_issue.subprocess, "run") as run_mock:
        rc = redeem_issue.main()

    run_mock.assert_not_called()
    assert rc == 1
    args, _ = redeem_issue.write_result.call_args
    assert args[0]["ok"] is False


def test_missing_amount_is_rejected(redeem_issue, monkeypatch):
    monkeypatch.setenv("ISSUE_BODY", "no structured fields here")
    monkeypatch.setenv("ISSUE_NUM", "3")
    monkeypatch.setenv("ISSUE_AUTHOR", "someuser")

    with mock.patch.object(redeem_issue.subprocess, "run") as run_mock:
        rc = redeem_issue.main()

    run_mock.assert_not_called()
    assert rc == 1
