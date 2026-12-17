"""Regression test for scripts/coin.py's cmd_approve.

Its SELECT only fetched (username, amount, coin_value) but a later print
statement read req['address'], which sqlite3.Row raises on as a missing key.
That exception was swallowed by the surrounding try/except and reported as a
failure (return 1) even though the approval (balance debit, transaction
insert, status update) had already been committed successfully. Any caller
checking the exit code would wrongly believe the approval failed.
"""

import argparse

import pytest

import coin


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    db_path = tmp_path / "coins_test.db"
    monkeypatch.setattr(coin, "DB_PATH", str(db_path))
    coin.init_db()
    return db_path


def test_approve_reports_success_and_debits_balance(isolated_db):
    conn = coin.get_db()
    conn.execute("INSERT INTO accounts (username, balance) VALUES ('henry', 100)")
    conn.commit()
    cur = conn.execute(
        "INSERT INTO redeem_requests (username, amount, coin_value, address, status) VALUES (?,?,?,?,'pending')",
        ("henry", 40, 28.8, "paypal:henry@example.com"),
    )
    req_id = cur.lastrowid
    conn.commit()
    conn.close()

    rc = coin.cmd_approve(argparse.Namespace(id=req_id))
    assert rc == 0

    conn = coin.get_db()
    assert coin.get_balance(conn, "henry") == 60
    row = conn.execute("SELECT status FROM redeem_requests WHERE id=?", (req_id,)).fetchone()
    assert row["status"] == "approved"
    conn.close()
