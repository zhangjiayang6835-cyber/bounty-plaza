"""
Regression tests for scripts/coin.py's auto-redeem balance deduction.

cmd_redeem(--auto) must not approve a redeem request unless it actually
succeeded in deducting the user's coin balance. scripts/auto_payout.py
pays out real crypto for every redeem_request left in 'approved' status,
so an approval that isn't backed by a real deduction is a double-spend.
"""
import os
import sys
from argparse import Namespace

import pytest

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import coin  # noqa: E402


@pytest.fixture
def coin_db(tmp_path, monkeypatch):
    monkeypatch.setattr(coin, "DB_PATH", str(tmp_path / "coins.db"))
    coin.init_db()


def _redeem_args(user, amount, auto=True):
    return Namespace(user=user, amount=amount, address="addr", auto=auto, json=False, note="")


def test_redeem_auto_rejected_when_balance_spent_concurrently(coin_db, monkeypatch):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('alice', 10)")
    conn.commit()
    conn.close()

    original_get_balance = coin.get_balance

    def racing_get_balance(conn, username):
        balance = original_get_balance(conn, username)
        # Simulate another transaction spending the balance in the window
        # between this read and cmd_redeem's later atomic deduction.
        other = coin.get_db()
        other.execute("UPDATE accounts SET balance = 0 WHERE username = ?", (username,))
        other.commit()
        other.close()
        return balance

    monkeypatch.setattr(coin, "get_balance", racing_get_balance)

    rc = coin.cmd_redeem(_redeem_args("alice", 10))
    assert rc == 1

    conn = coin.get_db()
    req = conn.execute("SELECT status FROM redeem_requests WHERE username='alice'").fetchone()
    approved_txs = conn.execute(
        "SELECT * FROM transactions WHERE from_user='alice' AND status='approved'"
    ).fetchall()
    conn.close()

    assert req["status"] != "approved"
    assert approved_txs == []


def test_redeem_auto_succeeds_and_deducts_balance(coin_db):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('bob', 10)")
    conn.commit()
    conn.close()

    rc = coin.cmd_redeem(_redeem_args("bob", 10))
    assert rc == 0

    conn = coin.get_db()
    req = conn.execute("SELECT status FROM redeem_requests WHERE username='bob'").fetchone()
    balance = coin.get_balance(conn, "bob")
    conn.close()

    assert req["status"] == "approved"
    assert balance == 0
