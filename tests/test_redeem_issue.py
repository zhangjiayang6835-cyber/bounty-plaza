"""Tests for scripts/redeem_issue.py — covers #4512: tie redemption to authenticated GitHub actor."""

import json
import os
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import redeem_issue  # noqa: E402


def _captured_run(env_overrides, body):
    """Run redeem_issue.main() with mocked env, capture subprocess args, return (args, result_dict)."""
    env = {
        "ISSUE_BODY": body,
        "ISSUE_NUM": "42",
    }
    env.update(env_overrides)

    # write_result writes to the project root (parent of scripts dir)
    result_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(redeem_issue.__file__))), "redeem_result_42.json")
    if os.path.exists(result_path):
        os.unlink(result_path)

    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        return type("FakeProc", (), {"stdout": json.dumps({"ok": True, "id": 7}), "stderr": ""})()

    with patch.dict(os.environ, env, clear=False), \
         patch.object(redeem_issue.subprocess, "run", side_effect=fake_run):
        redeem_issue.main()

    result = {}
    if os.path.exists(result_path):
        with open(result_path) as f:
            result = json.load(f)
    return captured.get("cmd"), result


def test_redeem_uses_actor_not_body_username():
    """Authenticated actor overrides forged username in issue body."""
    body = """用户名
attacker
兑换数量
100
收款地址
0xabc123"""
    cmd, result = _captured_run(
        {"ISSUE_ACTOR": "alice"},
        body,
    )
    assert "--user" in cmd
    idx = cmd.index("--user")
    assert cmd[idx + 1] == "alice", f"Expected actor 'alice', got {cmd[idx + 1]}"
    assert result["ok"] is True


def test_redeem_rejects_when_no_actor():
    """Without an authenticated actor, redemption must be rejected."""
    body = """用户名
alice
兑换数量
100
收款地址
0xabc123"""
    cmd, result = _captured_run({}, body)
    assert result["ok"] is False
    assert "解析失败" in result.get("error", "") or "字段" in result.get("error", "")


def test_redeem_rejects_nonpositive_amount():
    """Non-positive amount rejected before touching subprocess."""
    body = """用户名
alice
兑换数量
0
收款地址
0xabc123"""
    cmd, result = _captured_run({"ISSUE_ACTOR": "alice"}, body)
    assert result["ok"] is False
    assert "超出允许范围" in result.get("error", "")
