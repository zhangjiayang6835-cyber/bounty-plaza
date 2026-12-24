#!/usr/bin/env python3
import os, sys, json, time, hmac, hashlib, sqlite3, subprocess, urllib.request, urllib.parse, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "coins.db")
API_KEY = (os.environ.get("BINANCE_API_KEY") or "").strip()
SECRET = (os.environ.get("BINANCE_SECRET_KEY") or "").strip()

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def pending():
    c = db()
    rows = c.execute("SELECT * FROM redeem_requests WHERE status='approved' ORDER BY id ASC").fetchall()
    c.close()
    return rows

def withdraw(address, amount):
    ts = int(time.time() * 1000)
    amt = format(float(amount), '.8f').rstrip('0').rstrip('.')
    params = {"coin": "USDT", "network": "BSC", "address": address, "amount": amt, "timestamp": ts}
    q = urllib.parse.urlencode(sorted(params.items()))
    sig = hmac.new(SECRET.encode(), q.encode(), hashlib.sha256).hexdigest()
    params["signature"] = sig
    body = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(
        "https://api.binance.com/sapi/v1/capital/withdraw/apply",
        data=body,
        headers={"X-MBX-APIKEY": API_KEY, "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return True, r.read().decode()[:500]
    except urllib.error.HTTPError as e:
        return False, e.read().decode()[:500]
    except Exception as e:
        return False, str(e)

def main():
    if not API_KEY or not SECRET:
        print("no binance keys")
        return 1
    rows = pending()
    print("pending", len(rows))
    for r in rows:
        addr = r["address"]
        full = float(r["coin_value"])
        cands = [full]
        for x in (3500, 1000, 500, 200, 100, 50, 25, 10, 5, 1):
            if x < full and x not in cands:
                cands.append(x)
        ok = False
        for amt in cands:
            if amt <= 0:
                continue
            good, res = withdraw(addr, amt)
            print("try", amt, good, res)
            if good:
                ok = True
                c = db()
                c.execute("UPDATE redeem_requests SET status='paid', updated_at=datetime('now') WHERE id=?", (r["id"],))
                c.commit()
                c.close()
                with open(os.path.join(ROOT, "redeem_result_%s.json" % r["id"]), "w") as f:
                    json.dump({"ok": True, "id": r["id"], "amount": amt, "binance": res}, f)
                break
            low = res.lower()
            if not ("insufficient" in low or "balance" in low or "not enough" in low):
                return 1
        if not ok:
            print("all amounts failed for", r["id"])
            return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
