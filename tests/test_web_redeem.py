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


def test_redeem_endpoint_success(isolated_db, client):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('carol', 50)")
    conn.commit()
    conn.close()

    resp = client.post("/redeem", json={"username": "carol", "amount": 20, "address": "paypal:carol@example.com"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "approved"

    conn = coin.get_db()
    assert coin.get_balance(conn, "carol") == 30
    conn.close()


def test_redeem_endpoint_rejects_race_without_overdraft(isolated_db, client, monkeypatch):
    """Regression test: the old /redeem handler deducted unconditionally
    (`balance = balance - ?` with no `AND balance >= ?` guard at all), so a
    stale pre-flight read could let the balance go negative. The deduction
    must now be an atomic conditional UPDATE that re-validates against the
    live balance and refuses the redemption instead of overdrawing.
    """
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('dave', 5)")
    conn.commit()
    conn.close()

    monkeypatch.setattr(coin, "get_balance", lambda conn, user: 10_000)

    resp = client.post("/redeem", json={"username": "dave", "amount": 1000, "address": "paypal:dave@example.com"})
    assert resp.status_code == 409

    # Query raw SQL instead of coin.get_balance: the latter is still
    # monkeypatched here, and undoing it would also undo the isolated_db
    # fixture's DB_PATH patch since both share this test's monkeypatch
    # instance.
    conn = coin.get_db()
    row = conn.execute("SELECT balance FROM accounts WHERE username='dave'").fetchone()
    assert row["balance"] == 5
    row = conn.execute("SELECT status FROM redeem_requests WHERE username='dave'").fetchone()
    assert row["status"] == "rejected"
    tx = conn.execute("SELECT * FROM transactions WHERE from_user='dave'").fetchone()
    assert tx is None
    conn.close()
