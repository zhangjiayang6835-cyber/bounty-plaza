"""
Regression tests for scripts/redeem_issue.py.

Covers the identity-spoofing bug: the redeem workflow must always redeem
coins from the authenticated GitHub actor (ISSUE_AUTHOR, supplied by the
trusted GitHub Actions context), never from a free-text "用户名" field
inside the attacker-controlled issue body. Without this, anyone could open
a redeem issue claiming to be another user and drain that user's balance
to an address of their own choosing.
"""

import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(ROOT, "scripts", "redeem_issue.py")

spec = importlib.util.spec_from_file_location("redeem_issue", SCRIPT_PATH)
redeem_issue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(redeem_issue)


def _result_path(issue_num):
    return os.path.join(ROOT, f"redeem_result_{issue_num}.json")


def _cleanup(issue_num):
    path = _result_path(issue_num)
    if os.path.exists(path):
        os.remove(path)


def _set_env(monkeypatch, body, issue_num, issue_author):
    monkeypatch.setenv("ISSUE_BODY", body)
    monkeypatch.setenv("ISSUE_NUM", issue_num)
    if issue_author is None:
        monkeypatch.delenv("ISSUE_AUTHOR", raising=False)
    else:
        monkeypatch.setenv("ISSUE_AUTHOR", issue_author)


def test_redeem_uses_authenticated_actor_not_body_username(monkeypatch):
    """An attacker typing someone else's name in the body must not be honored."""
    issue_num = "900001"
    body = (
        "### 用户名 / Username\n"
        "admin\n"
        "### 兑换数量 / Amount\n"
        "500\n"
        "### 收款地址 / Address\n"
        "TAttackerAddressXXXXXXXXXXXXXXXXXX\n"
    )
    _set_env(monkeypatch, body, issue_num, issue_author="real-attacker")

    captured = {}

    def fake_run(cmd, capture_output, text, cwd):
        captured["cmd"] = cmd
        payload = {"ok": True, "id": 1, "username": cmd[cmd.index("--user") + 1]}
        return type(
            "Result", (), {"stdout": json.dumps(payload), "stderr": "", "returncode": 0}
        )()

    monkeypatch.setattr(redeem_issue.subprocess, "run", fake_run)

    try:
        rc = redeem_issue.main()
        assert rc == 0
        cmd = captured["cmd"]
        user_value = cmd[cmd.index("--user") + 1]
        assert user_value == "real-attacker"
        assert user_value != "admin"
    finally:
        _cleanup(issue_num)


def test_redeem_fails_without_authenticated_actor(monkeypatch):
    """If the workflow fails to supply ISSUE_AUTHOR, redemption must be refused."""
    issue_num = "900002"
    body = (
        "### 用户名 / Username\n"
        "admin\n"
        "### 兑换数量 / Amount\n"
        "100\n"
        "### 收款地址 / Address\n"
        "TSomeAddress\n"
    )
    _set_env(monkeypatch, body, issue_num, issue_author=None)

    def fake_run(*args, **kwargs):
        raise AssertionError("coin.py must not be invoked without a verified identity")

    monkeypatch.setattr(redeem_issue.subprocess, "run", fake_run)

    try:
        rc = redeem_issue.main()
        assert rc == 1
        with open(_result_path(issue_num), encoding="utf-8") as f:
            result = json.load(f)
        assert result["ok"] is False
    finally:
        _cleanup(issue_num)
