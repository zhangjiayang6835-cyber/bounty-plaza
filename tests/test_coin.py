"""Tests for scripts/coin.py — covers #4513: reject non-positive transfer amounts."""

import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import coin  # noqa: E402


def _tmp_db():
    """Point coin.DB_PATH at a fresh temp SQLite DB and initialize it."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.unlink(path)
    coin.DB_PATH = path
    coin.init_db()
    return path


def _ns(**kw):
    return argparse.Namespace(**kw)


def test_transfer_rejects_zero_amount():
    _tmp_db()
    conn = coin.get_db()
    coin.ensure_account(conn, "alice")
    coin.ensure_account(conn, "bob")
    conn.commit()
    conn.close()
    args = _ns(from_user="alice", to_user="bob", amount=0, reason="")
    assert coin.cmd_transfer(args) == 1


def test_transfer_rejects_negative_amount():
    _tmp_db()
    args = _ns(from_user="alice", to_user="bob", amount=-5, reason="")
    assert coin.cmd_transfer(args) == 1


def test_transfer_positive_amount_succeeds():
    _tmp_db()
    conn = coin.get_db()
    coin.ensure_account(conn, "alice")
    coin.ensure_account(conn, "bob")
    conn.execute("UPDATE accounts SET balance = 100 WHERE username = 'alice'")
    conn.commit()
    conn.close()
    args = _ns(from_user="alice", to_user="bob", amount=30, reason="test")
    assert coin.cmd_transfer(args) == 0
    conn = coin.get_db()
    assert coin.get_balance(conn, "alice") == 70
    assert coin.get_balance(conn, "bob") == 30
    conn.close()


def test_transfer_insufficient_balance_rejected():
    _tmp_db()
    conn = coin.get_db()
    coin.ensure_account(conn, "alice")
    coin.ensure_account(conn, "bob")
    conn.execute("UPDATE accounts SET balance = 5 WHERE username = 'alice'")
    conn.commit()
    conn.close()
    args = _ns(from_user="alice", to_user="bob", amount=50, reason="test")
    assert coin.cmd_transfer(args) == 1
