"""
Tests for web/app.py's /redeem endpoint.

Covers the double-spend race: two concurrent redeem requests for the same
user, both reading the balance before either writes, must not both succeed
and must not crash the server with an unhandled sqlite3.IntegrityError.
"""

import os
import sys
import threading

import pytest
from fastapi import HTTPException

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
WEB_DIR = os.path.join(REPO_ROOT, "web")

for p in (SCRIPTS_DIR, WEB_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import coin  # noqa: E402
import app as webapp  # noqa: E402


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    """Point coin.py (and therefore web/app.py) at a throwaway sqlite file."""
    db_dir = tmp_path / "data"
    db_dir.mkdir()
    monkeypatch.setattr(coin, "DB_DIR", str(db_dir))
    monkeypatch.setattr(coin, "DB_PATH", str(db_dir / "coins.db"))
    coin.init_db()
    return coin


def _set_balance(username: str, balance: int):
    conn = coin.get_db()
    coin.ensure_account(conn, username)
    conn.execute(
        "UPDATE accounts SET balance = ? WHERE username = ?", (balance, username)
    )
    conn.commit()
    conn.close()


def test_redeem_rejects_insufficient_balance(isolated_db):
    _set_balance("alice", 10)
    req = webapp.RedeemRequest(username="alice", amount=100, address="paypal:a@example.com")
    with pytest.raises(HTTPException) as exc:
        webapp.create_redeem(req)
    assert exc.value.status_code == 400
    assert coin.get_balance(coin.get_db(), "alice") == 10


def test_redeem_success_deducts_balance(isolated_db):
    _set_balance("alice", 100)
    req = webapp.RedeemRequest(username="alice", amount=60, address="paypal:a@example.com")
    result = webapp.create_redeem(req)
    assert result["status"] == "approved"
    assert coin.get_balance(coin.get_db(), "alice") == 40


def test_concurrent_redeem_cannot_double_spend(isolated_db):
    """
    Two requests race on the same stale balance read (both see balance=100
    and both think a 100-coin redemption is allowed). Without an atomic
    guard on the balance deduction, the loser used to crash with an
    unhandled sqlite3.IntegrityError instead of a clean HTTP error, and
    could leave the connection unclosed. Exactly one must win; the other
    must fail cleanly, and the final balance must never go negative.
    """
    _set_balance("alice", 100)

    barrier = threading.Barrier(2)
    original_get_balance = coin.get_balance

    def synced_get_balance(conn, username):
        balance = original_get_balance(conn, username)
        barrier.wait(timeout=5)  # force both threads past the read before either writes
        return balance

    outcomes = []
    lock = threading.Lock()

    def worker():
        req = webapp.RedeemRequest(username="alice", amount=100, address="paypal:a@example.com")
        try:
            result = webapp.create_redeem(req)
            with lock:
                outcomes.append(("ok", result))
        except HTTPException as e:
            with lock:
                outcomes.append(("http_error", e.status_code))
        except Exception as e:  # the bug: an unhandled sqlite3.IntegrityError
            with lock:
                outcomes.append(("crash", e))

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(coin, "get_balance", synced_get_balance)
        threads = [threading.Thread(target=worker) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

    assert len(outcomes) == 2
    crashes = [o for o in outcomes if o[0] == "crash"]
    assert not crashes, f"redeem crashed instead of failing cleanly: {crashes}"

    successes = [o for o in outcomes if o[0] == "ok"]
    rejections = [o for o in outcomes if o[0] == "http_error"]
    assert len(successes) == 1, f"expected exactly one winner, got: {outcomes}"
    assert len(rejections) == 1
    assert rejections[0][1] == 409

    final_balance = coin.get_balance(coin.get_db(), "alice")
    assert final_balance == 0
