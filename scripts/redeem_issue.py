#!/usr/bin/env python3
"""redeem_issue.py — Parse Issue body and process redemption."""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def parse_fields(body):
    """Extract username/amount/address written in the Issue body (untrusted text)."""
    lines = body.split('\n')
    username = ''
    amount = ''
    address = ''

    for i, line in enumerate(lines):
        stripped = line.strip()
        if '用户名' in stripped and i + 1 < len(lines):
            username = lines[i + 1].strip()
        if '兑换数量' in stripped and i + 1 < len(lines):
            raw_amt = lines[i + 1].strip()
            amount = ''.join(c for c in raw_amt if c.isdigit())
        if '收款地址' in stripped and i + 1 < len(lines):
            address = lines[i + 1].strip()

    return username, amount, address


def main():
    body = os.environ.get('ISSUE_BODY', '')
    issue_num = os.environ.get('ISSUE_NUM', '0')
    actor = os.environ.get('ACTOR', '').strip()

    username, amount, address = parse_fields(body)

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

    # 身份校验：Issue 正文中的用户名是任何人都能填写的文本，必须与实际发起
    # 该事件的 GitHub 用户一致，否则任何人都能冒充他人兑换余额到自己的收款地址。
    if not actor or username.strip().lower() != actor.lower():
        result = {
            "ok": False,
            "error": f"身份校验失败: Issue 填写用户名 '{username}' 与实际操作者 '{actor}' 不一致，拒绝兑换",
        }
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
