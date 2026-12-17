"""
Tests for the self-service /redeem endpoint in web/app.py.

Covers the race condition where the balance check (coin.get_balance) and the
balance deduction were not atomic: a concurrent request could pass the
Python-level check with a stale balance and then push the account balance
below zero (or crash with an unhandled sqlite3.IntegrityError) because the
deduction UPDATE did not re-verify the balance.
"""
import os
import sys

import pytest
from fastapi import HTTPException

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "web"))

import coin  # noqa: E402
import app as webapp  # noqa: E402


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_path = str(tmp_path / "coins.db")
    monkeypatch.setattr(coin, "DB_PATH", db_path)
    coin.init_db()

    conn = coin.get_db()
    coin.ensure_account(conn, "alice")
    conn.execute("UPDATE accounts SET balance = 10 WHERE username = 'alice'")
    conn.commit()
    conn.close()
    return db_path


def real_balance(username):
    # Query the DB directly rather than via coin.get_balance, since tests
    # monkeypatch that function to simulate a stale read.
    conn = coin.get_db()
    row = conn.execute("SELECT balance FROM accounts WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row["balance"] if row else 0


def test_redeem_success_deducts_balance(temp_db):
    req = webapp.RedeemRequest(username="alice", amount=10, address="addr-1")
    result = webapp.create_redeem(req)
    assert result["status"] == "approved"
    assert real_balance("alice") == 0


def test_redeem_rejects_when_balance_already_spent(temp_db, monkeypatch):
    """
    Simulate a race: the pre-check sees a stale balance (10) that a
    concurrent request has already consumed, so the real balance is 0.
    The atomic deduction must refuse the request with a clean error
    instead of letting the balance go negative or crashing.
    """
    conn = coin.get_db()
    conn.execute("UPDATE accounts SET balance = 0 WHERE username = 'alice'")
    conn.commit()
    conn.close()

    monkeypatch.setattr(coin, "get_balance", lambda conn, username: 10)

    req = webapp.RedeemRequest(username="alice", amount=10, address="addr-2")
    with pytest.raises(HTTPException) as exc_info:
        webapp.create_redeem(req)

    assert exc_info.value.status_code == 409
    assert real_balance("alice") == 0

    conn = coin.get_db()
    pending = conn.execute(
        "SELECT * FROM redeem_requests WHERE username = 'alice' AND status != 'rejected'"
    ).fetchall()
    conn.close()
    assert pending == []


def test_redeem_insufficient_balance_rejected_up_front(temp_db):
    req = webapp.RedeemRequest(username="alice", amount=1000, address="addr-3")
    with pytest.raises(HTTPException) as exc_info:
        webapp.create_redeem(req)
    assert exc_info.value.status_code == 400
    assert real_balance("alice") == 10
