import argparse

import pytest

import coin


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    db_path = tmp_path / "coins_test.db"
    monkeypatch.setattr(coin, "DB_PATH", str(db_path))
    coin.init_db()
    return db_path


def make_redeem_args(user, amount, auto=True, json=False):
    return argparse.Namespace(
        user=user, amount=amount, address="paypal:test@example.com",
        auto=auto, json=json, note="",
    )


def test_auto_redeem_success(isolated_db):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('alice', 100)")
    conn.commit()
    conn.close()

    rc = coin.cmd_redeem(make_redeem_args("alice", 30))
    assert rc == 0

    conn = coin.get_db()
    assert coin.get_balance(conn, "alice") == 70
    row = conn.execute("SELECT status FROM redeem_requests WHERE username='alice'").fetchone()
    assert row["status"] == "approved"
    tx = conn.execute("SELECT * FROM transactions WHERE from_user='alice' AND status='approved'").fetchone()
    assert tx is not None
    assert tx["amount"] == 30
    conn.close()


def test_auto_redeem_rejects_when_balance_drops_before_deduction(isolated_db, monkeypatch):
    """Regression test for a TOCTOU double-spend: the pre-flight balance
    check and the actual deduction used to be two separate steps. If a
    concurrent transfer drained the account in between (simulated here via
    a stale get_balance), the old code still marked the redeem 'approved'
    without the coins ever being subtracted. The atomic conditional UPDATE
    must be the real guard and must reject the redemption instead.
    """
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('bob', 5)")
    conn.commit()
    conn.close()

    monkeypatch.setattr(coin, "get_balance", lambda conn, user: 10_000)

    rc = coin.cmd_redeem(make_redeem_args("bob", 1000))
    assert rc == 1

    # Query raw SQL instead of coin.get_balance: the latter is still
    # monkeypatched here, and undoing it would also undo the isolated_db
    # fixture's DB_PATH patch since both share this test's monkeypatch
    # instance.
    conn = coin.get_db()
    row = conn.execute("SELECT balance FROM accounts WHERE username='bob'").fetchone()
    assert row["balance"] == 5
    row = conn.execute("SELECT status FROM redeem_requests WHERE username='bob'").fetchone()
    assert row["status"] == "rejected"
    tx = conn.execute("SELECT * FROM transactions WHERE from_user='bob'").fetchone()
    assert tx is None
    conn.close()


def test_auto_redeem_insufficient_balance_rejected_upfront(isolated_db):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('eve', 10)")
    conn.commit()
    conn.close()

    rc = coin.cmd_redeem(make_redeem_args("eve", 50))
    assert rc == 1

    conn = coin.get_db()
    assert coin.get_balance(conn, "eve") == 10
    conn.close()
