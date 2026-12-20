"""Tests for scripts/redeem_issue.py — security fix for username spoofing.

Tests that the authenticated issue author (ISSUE_AUTHOR) is used as the
redemption identity, never the username parsed from attacker-controlled
issue body text.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest


class TestRedeemIssueSecurity(unittest.TestCase):
    """Security tests: username must come from ISSUE_AUTHOR, not body text."""

    def _run_redeem(self, issue_author, issue_body, issue_num='999'):
        """Run redeem_issue.py as subprocess and return (returncode, stdout, parsed_result)."""
        scripts_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'
        )
        repo_root = os.path.dirname(scripts_dir)
        result_file = os.path.join(repo_root, f'redeem_result_{issue_num}.json')

        # Clean up any stale result file
        if os.path.exists(result_file):
            os.remove(result_file)

        env = os.environ.copy()
        env.update({
            'ISSUE_NUM': issue_num,
            'ISSUE_AUTHOR': issue_author,
            'ISSUE_BODY': issue_body,
        })

        proc = subprocess.run(
            [sys.executable, os.path.join(scripts_dir, 'redeem_issue.py')],
            capture_output=True, text=True, env=env, cwd=repo_root, timeout=30
        )

        result = {}
        if os.path.exists(result_file):
            with open(result_file) as f:
                result = json.load(f)

        return proc.returncode, proc.stdout, result

    def test_missing_issue_author_rejected(self):
        """Without ISSUE_AUTHOR, redemption is rejected with clear error."""
        body = """用户名
realuser
兑换数量
100
收款地址
0xdeadbeef
"""
        rc, stdout, result = self._run_redeem('', body)
        self.assertFalse(result.get('ok', False))
        self.assertIn('ISSUE_AUTHOR', result.get('error', ''))

    def test_body_username_ignored_in_favor_of_authenticated_author(self):
        """When body claims 'attacker' but ISSUE_AUTHOR is 'realuser', the
        redemption uses 'realuser'. We verify by checking the command line
        passed to coin.py includes the authenticated author."""
        body = """用户名
attacker
兑换数量
100
收款地址
0xdeadbeef
"""
        rc, stdout, result = self._run_redeem('realuser', body)
        # The script should attempt redemption (not fail at auth stage)
        # stdout from the script includes the coin.py JSON output or error
        combined = stdout + result.get('error', '')
        # The authenticated user should appear, not the body-claimed one
        self.assertIn('realuser', combined)
        self.assertNotIn('attacker', combined)

    def test_no_body_username_still_uses_authenticated_author(self):
        """When body has no username field, ISSUE_AUTHOR is still used."""
        body = """兑换数量
100
收款地址
0xdeadbeef
"""
        rc, stdout, result = self._run_redeem('realuser', body)
        combined = stdout + result.get('error', '')
        self.assertIn('realuser', combined)

    def test_empty_body_uses_authenticated_author(self):
        """Empty body still uses ISSUE_AUTHOR as the identity (fails at amount parsing,
        which comes after the auth check, so ISSUE_AUTHOR is still validated first)."""
        body = ""
        rc, stdout, result = self._run_redeem('realuser', body)
        # With empty body, the script should fail at amount parsing (no amount),
        # NOT at the ISSUE_AUTHOR check. So the error should NOT mention ISSUE_AUTHOR.
        self.assertNotIn('ISSUE_AUTHOR', result.get('error', ''))
        self.assertIn('无法解析金额', result.get('error', ''))


if __name__ == '__main__':
    unittest.main()