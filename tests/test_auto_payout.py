#!/usr/bin/env python3
"""Regression tests for scripts/auto_payout.py.

Guards against a payout bug where, if the Binance hot wallet could not
cover the full redeem amount, the script would retry with much smaller
"round" amounts and mark the *entire* redeem request as 'paid' the moment
any smaller amount succeeded -- silently shortchanging contributors out of
the difference while closing the request as fully settled.
"""

import os
import sqlite3
import sys

import pytest

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SCRIPTS_DIR)

import auto_payout  # noqa: E402


def make_db(path):
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE redeem_requests (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT NOT NULL,
            amount      INTEGER NOT NULL,
            coin_value  REAL NOT NULL,
            address     TEXT NOT NULL,
            status      TEXT NOT NULL DEFAULT 'pending',
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


def insert_request(db_path, coin_value):
    conn = sqlite3.connect(db_path)
    cur = conn.execute(
        "INSERT INTO redeem_requests (username, amount, coin_value, address, status) VALUES (?,?,?,?,'approved')",
        ("alice", 1000, coin_value, "0xdeadbeef"),
    )
    conn.commit()
    req_id = cur.lastrowid
    conn.close()
    return req_id


def status_of(db_path, req_id):
    conn = sqlite3.connect(db_path)
    row = conn.execute("SELECT status FROM redeem_requests WHERE id=?", (req_id,)).fetchone()
    conn.close()
    return row[0]


@pytest.fixture
def payout_env(tmp_path, monkeypatch):
    db_path = str(tmp_path / "coins.db")
    make_db(db_path)
    monkeypatch.setattr(auto_payout, "DB", db_path)
    monkeypatch.setattr(auto_payout, "API_KEY", "test-key")
    monkeypatch.setattr(auto_payout, "SECRET", "test-secret")
    monkeypatch.setattr(auto_payout, "ROOT", str(tmp_path))
    return db_path


def test_full_withdrawal_success_marks_paid(payout_env, monkeypatch):
    db_path = payout_env
    req_id = insert_request(db_path, coin_value=925.0)

    calls = []

    def fake_withdraw(address, amount):
        calls.append(amount)
        return True, "ok"

    monkeypatch.setattr(auto_payout, "withdraw", fake_withdraw)

    rc = auto_payout.main()

    assert rc == 0
    assert calls == [925.0]
    assert status_of(db_path, req_id) == "paid"


def test_insufficient_hot_wallet_balance_does_not_mark_paid(payout_env, monkeypatch):
    """If the full amount can't be sent, the request must stay 'approved'
    (not silently closed out for a smaller, partial amount)."""
    db_path = payout_env
    req_id = insert_request(db_path, coin_value=925.0)

    calls = []

    def fake_withdraw(address, amount):
        calls.append(amount)
        # Simulate Binance rejecting the full amount for insufficient hot
        # wallet balance. A buggy implementation would retry with smaller
        # "round" amounts (3500, 1000, 500, ... 1) and accept the first
        # that succeeds.
        return False, "Insufficient balance for this withdrawal."

    monkeypatch.setattr(auto_payout, "withdraw", fake_withdraw)

    rc = auto_payout.main()

    assert rc == 1
    # Only the full owed amount should ever be attempted -- no fallback
    # to smaller amounts that would under-pay the contributor.
    assert calls == [925.0]
    assert status_of(db_path, req_id) == "approved"


def test_hot_wallet_can_only_cover_partial_amount(payout_env, monkeypatch):
    """Reproduces the original bug directly: the full amount fails (hot
    wallet too low) but a much smaller amount would succeed. The request
    must NOT be marked 'paid' off the back of that smaller amount -- the
    contributor is still owed the rest."""
    db_path = payout_env
    req_id = insert_request(db_path, coin_value=925.0)

    calls = []

    def fake_withdraw(address, amount):
        calls.append(amount)
        # Hot wallet only has enough for a small, round amount.
        if amount == 925.0:
            return False, "Insufficient balance for this withdrawal."
        return True, "ok"

    monkeypatch.setattr(auto_payout, "withdraw", fake_withdraw)

    rc = auto_payout.main()

    assert rc == 1
    assert calls == [925.0]  # never attempts a smaller, short-paying amount
    assert status_of(db_path, req_id) == "approved"
