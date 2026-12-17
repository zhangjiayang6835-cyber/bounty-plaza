import argparse
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import coin  # noqa: E402


@pytest.fixture
def coin_db(tmp_path, monkeypatch):
    db_path = tmp_path / "coins.db"
    monkeypatch.setattr(coin, "DB_DIR", str(tmp_path))
    monkeypatch.setattr(coin, "DB_PATH", str(db_path))
    coin.init_db()
    return coin


def make_args(**kwargs):
    defaults = {"reason": "", "json": False, "note": ""}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def seed(conn_db, user, amount):
    conn = conn_db.get_db()
    conn_db.ensure_account(conn, user)
    conn.execute("UPDATE accounts SET balance = ? WHERE username = ?", (amount, user))
    conn.commit()
    conn.close()


def test_transfer_rejects_negative_amount(coin_db):
    seed(coin_db, "victim", 500)

    rc = coin_db.cmd_transfer(make_args(from_user="attacker", to_user="victim", amount=-100))

    assert rc == 1
    conn = coin_db.get_db()
    assert coin_db.get_balance(conn, "attacker") == 0
    assert coin_db.get_balance(conn, "victim") == 500
    conn.close()


def test_transfer_rejects_zero_amount(coin_db):
    seed(coin_db, "attacker", 10)
    seed(coin_db, "victim", 10)

    rc = coin_db.cmd_transfer(make_args(from_user="attacker", to_user="victim", amount=0))

    assert rc == 1
    conn = coin_db.get_db()
    assert coin_db.get_balance(conn, "attacker") == 10
    assert coin_db.get_balance(conn, "victim") == 10
    conn.close()


def test_transfer_positive_amount_still_works(coin_db):
    seed(coin_db, "admin", 1000)

    rc = coin_db.cmd_transfer(make_args(from_user="admin", to_user="attacker", amount=50))

    assert rc == 0
    conn = coin_db.get_db()
    assert coin_db.get_balance(conn, "admin") == 950
    assert coin_db.get_balance(conn, "attacker") == 50
    conn.close()


def test_transfer_insufficient_balance_rejected(coin_db):
    seed(coin_db, "attacker", 5)
    seed(coin_db, "victim", 5)

    rc = coin_db.cmd_transfer(make_args(from_user="attacker", to_user="victim", amount=100))

    assert rc == 1
    conn = coin_db.get_db()
    assert coin_db.get_balance(conn, "attacker") == 5
    assert coin_db.get_balance(conn, "victim") == 5
    conn.close()
