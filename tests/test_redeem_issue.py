"""Tests for scripts/redeem_issue.py — identity verification on auto-redeem."""

import importlib.util
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")

spec = importlib.util.spec_from_file_location("redeem_issue", os.path.join(SCRIPTS, "redeem_issue.py"))
redeem_issue = importlib.util.module_from_spec(spec)
sys.modules["redeem_issue"] = redeem_issue
spec.loader.exec_module(redeem_issue)


SAMPLE_BODY = """用户名 / Username
alice
兑换数量 / Amount
100
收款地址 / Address
TAliceAddress123
"""


@pytest.fixture
def captured_results(monkeypatch):
    results = []
    monkeypatch.setattr(redeem_issue, "write_result", lambda data, issue_num="0": results.append(data))
    return results


@pytest.fixture
def forbid_subprocess(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("subprocess.run must not be called when identity verification fails")
    monkeypatch.setattr(redeem_issue.subprocess, "run", fail)


def test_parse_fields_extracts_username_amount_address():
    username, amount, address = redeem_issue.parse_fields(SAMPLE_BODY)
    assert username == "alice"
    assert amount == "100"
    assert address == "TAliceAddress123"


def test_main_rejects_when_actor_does_not_match_username(monkeypatch, captured_results, forbid_subprocess):
    monkeypatch.setenv("ISSUE_BODY", SAMPLE_BODY)
    monkeypatch.setenv("ISSUE_NUM", "1")
    monkeypatch.setenv("ACTOR", "mallory")

    rc = redeem_issue.main()

    assert rc == 1
    assert len(captured_results) == 1
    assert captured_results[0]["ok"] is False
    assert "身份校验失败" in captured_results[0]["error"]


def test_main_rejects_when_actor_missing(monkeypatch, captured_results, forbid_subprocess):
    monkeypatch.setenv("ISSUE_BODY", SAMPLE_BODY)
    monkeypatch.setenv("ISSUE_NUM", "2")
    monkeypatch.delenv("ACTOR", raising=False)

    rc = redeem_issue.main()

    assert rc == 1
    assert captured_results[0]["ok"] is False


def test_main_proceeds_when_actor_matches_username_case_insensitive(monkeypatch, captured_results):
    monkeypatch.setenv("ISSUE_BODY", SAMPLE_BODY)
    monkeypatch.setenv("ISSUE_NUM", "3")
    monkeypatch.setenv("ACTOR", "Alice")

    calls = []

    class FakeProc:
        stdout = '{"ok": true, "id": 1}'
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return FakeProc()

    monkeypatch.setattr(redeem_issue.subprocess, "run", fake_run)

    rc = redeem_issue.main()

    assert rc == 0
    assert len(calls) == 1
    assert "--user" in calls[0] and "alice" in calls[0]
    assert captured_results[0]["ok"] is True


def test_main_rejects_out_of_range_amount(monkeypatch, captured_results, forbid_subprocess):
    body = SAMPLE_BODY.replace("100", "99999999999")
    monkeypatch.setenv("ISSUE_BODY", body)
    monkeypatch.setenv("ISSUE_NUM", "4")
    monkeypatch.setenv("ACTOR", "alice")

    rc = redeem_issue.main()

    assert rc == 1
    assert "超出允许范围" in captured_results[0]["error"]
