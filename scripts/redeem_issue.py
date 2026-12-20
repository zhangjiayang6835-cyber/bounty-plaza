#!/usr/bin/env python3
"""redeem_issue.py — Parse Issue body and process redemption."""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    body = os.environ.get('ISSUE_BODY', '')
    issue_num = os.environ.get('ISSUE_NUM', '0')

    # The authenticated GitHub actor who triggered the redeem (comment /redeem
    # or opened/labeled the issue). This is the trust boundary: payouts must be
    # tied to the actor, never to username text parsed from the issue body,
    # which an attacker can forge to impersonate another user.
    actor = os.environ.get('ISSUE_ACTOR', '').strip()

    # Parse Issue body
    lines = body.split('\n')
    username = actor or ''
    amount = ''
    address = ''

    for i, line in enumerate(lines):
        stripped = line.strip()
        if '兑换数量' in stripped and i + 1 < len(lines):
            raw_amt = lines[i + 1].strip()
            amount = ''.join(c for c in raw_amt if c.isdigit())
        if '收款地址' in stripped and i + 1 < len(lines):
            address = lines[i + 1].strip()

    if amount:
        amount_int = int(amount)
        if amount_int <= 0 or amount_int > 10**9:
            result = {'ok': False, 'error': f'金额超出允许范围: {amount_int}'}
            write_result(result, issue_num)
            return 1
    else:
        result = {'ok': False, 'error': '无法解析金额'}
        write_result(result, issue_num)
        return 1

    if not username or not amount or not address:
        result = {"ok": False, "error": f"字段解析失败: user={username} amt={amount} addr={address}"}
        write_result(result, issue_num)
        return 1

    # Run coin.py redeem --auto --json
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, 'coin.py'), 'redeem',
         '--auto', '--json',
         '--user', username,
         '--amount', amount,
         '--address', address,
         '--note', f'GitHub Issue #{issue_num}'],
        capture_output=True, text=True, cwd=os.path.dirname(HERE)
    )

    stdout = proc.stdout.strip()
    stderr = proc.stderr.strip()

    try:
        result = json.loads(stdout)
    except json.JSONDecodeError:
        result = {"ok": False, "error": stdout[:200] or stderr[:200]}

    write_result(result, issue_num)
    return 0 if result.get('ok') else 1


def write_result(data: dict, issue_num: str = '0'):
    path = os.path.join(os.path.dirname(HERE), f'redeem_result_{issue_num}.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    sys.exit(main())
