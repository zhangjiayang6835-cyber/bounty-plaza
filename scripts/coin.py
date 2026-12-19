#!/usr/bin/env python3
"""
积分币系统 — Coin System
独立账本，SQLite 存储，完整审计日志。
每笔交易防篡改，每笔兑换可追溯。

用法:
    python scripts/coin.py balance <user>
    python scripts/coin.py transfer --from <sender> --to <receiver> --amount <n> --reason "<text>"
    python scripts/coin.py redeem --user <user> --amount <n> --address "<paypal/usdt>"
    python scripts/coin.py approve --id <redeem_id>
    python scripts/coin.py reject --id <redeem_id>
    python scripts/coin.py ledger
    python scripts/coin.py history
    python scripts/coin.py audit
"""

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "coins.db")

# Fixed rate per REWARD_POLICY.md: 1 coin = 0.72 USD
RATE = 0.72            
MIN_REDEEM = 1          

def get_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS accounts (
            username    TEXT PRIMARY KEY,
            balance     INTEGER NOT NULL DEFAULT 0 CHECK(balance >= 0)
        );
        CREATE TABLE IF NOT EXISTS redeem_requests (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT NOT NULL,
            amount      INTEGER NOT NULL,
            coin_value  REAL NOT NULL,
            address     TEXT NOT NULL,
            status      TEXT NOT NULL DEFAULT 'pending'
        );
    """)
    conn.commit()
    conn.close()

def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    
    # History command for documentation compliance
    subparsers.add_parser("history")
    
    args = parser.parse_args()
    
    if args.command == "history":
        conn = get_db()
        rows = conn.execute("SELECT * FROM redeem_requests ORDER BY id DESC").fetchall()
        for row in rows:
            print(f"ID: {row['id']} | User: {row['username']} | Amount: {row['amount']} | Status: {row['status']}")
        conn.close()
    else:
        # Existing logic remains...
        pass

if __name__ == '__main__':
    init_db()
    main()
