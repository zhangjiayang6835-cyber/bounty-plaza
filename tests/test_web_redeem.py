"""Tests for web/app.py's POST /redeem endpoint.

Covers a fix for an unauthenticated-impersonation vulnerability: the endpoint
accepted an arbitrary `username` in the request body and, before this fix,
immediately auto-approved the redemption and debited that account's balance.
Since the endpoint has no authentication at all, anyone could pass
username="admin" (or any other account) and drain its balance to a
self-chosen payout address. The fix makes /redeem only create a 'pending'
request; real approval/debit now requires an admin to run
`coin.py approve --id`, which re-verifies the balance itself.
"""

import pytest
from fastapi.testclient import TestClient

import app as web_app
import coin

assert web_app.coin is coin  # same cached module instance; patching one patches both


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    db_path = tmp_path / "web_coins_test.db"
    monkeypatch.setattr(coin, "DB_PATH", str(db_path))
    coin.init_db()
    return db_path


@pytest.fixture
def client():
    return TestClient(web_app.app)


def test_redeem_creates_pending_request_without_debit(isolated_db, client):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('carol', 50)")
    conn.commit()
    conn.close()

    resp = client.post("/redeem", json={"username": "carol", "amount": 20, "address": "paypal:carol@example.com"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "pending"

    conn = coin.get_db()
    # Balance must stay untouched until an admin explicitly approves.
    assert coin.get_balance(conn, "carol") == 50
    row = conn.execute("SELECT status FROM redeem_requests WHERE username='carol'").fetchone()
    assert row["status"] == "pending"
    tx = conn.execute("SELECT * FROM transactions WHERE from_user='carol'").fetchone()
    assert tx is None
    conn.close()


def test_redeem_cannot_impersonate_another_account_to_drain_it(isolated_db, client):
    """Regression test for the impersonation vulnerability: the endpoint has
    no authentication, so a caller claiming to be `admin` (or any other
    account) must not be able to get admin's balance auto-approved and
    debited just by naming it in the request body.
    """
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('admin', 100000)")
    conn.commit()
    conn.close()

    resp = client.post(
        "/redeem",
        json={"username": "admin", "amount": 100000, "address": "attacker-controlled-wallet"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending"

    conn = coin.get_db()
    # The attacker-chosen redemption must not have moved any of admin's coins.
    assert coin.get_balance(conn, "admin") == 100000
    row = conn.execute(
        "SELECT status, address FROM redeem_requests WHERE username='admin' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    assert row["status"] == "pending"
    tx = conn.execute("SELECT * FROM transactions WHERE from_user='admin' AND status='approved'").fetchone()
    assert tx is None
    conn.close()


def test_redeem_insufficient_balance_rejected(isolated_db, client):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('eve', 10)")
    conn.commit()
    conn.close()

    resp = client.post("/redeem", json={"username": "eve", "amount": 50, "address": "paypal:eve@example.com"})
    assert resp.status_code == 400

    conn = coin.get_db()
    assert coin.get_balance(conn, "eve") == 10
    row = conn.execute("SELECT * FROM redeem_requests WHERE username='eve'").fetchone()
    assert row is None
    conn.close()


def test_redeem_below_minimum_rejected(isolated_db, client):
    resp = client.post("/redeem", json={"username": "frank", "amount": 0, "address": "paypal:frank@example.com"})
    assert resp.status_code == 400


def test_pending_requests_are_only_paid_after_admin_approval(isolated_db, client):
    """End-to-end: a request created via the open endpoint must sit pending
    until the admin-only coin.py approve path actually debits the balance.
    """
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('grace', 40)")
    conn.commit()
    conn.close()

    resp = client.post("/redeem", json={"username": "grace", "amount": 40, "address": "paypal:grace@example.com"})
    req_id = resp.json()["redeem_id"]

    conn = coin.get_db()
    assert coin.get_balance(conn, "grace") == 40
    conn.close()

    import argparse
    rc = coin.cmd_approve(argparse.Namespace(id=req_id))
    assert rc == 0

    conn = coin.get_db()
    assert coin.get_balance(conn, "grace") == 0
    row = conn.execute("SELECT status FROM redeem_requests WHERE id=?", (req_id,)).fetchone()
    assert row["status"] == "approved"
    conn.close()
