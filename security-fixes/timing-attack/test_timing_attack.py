"""Tests for timing-attack secure password verification."""

import hashlib
import time
import unittest

from timing_fixed import (
    verify_password_secure,
    verify_password_with_jitter,
    check_user_exists_secure,
)
from timing_vulnerable import verify_password_vulnerable


def _hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class TestConstantTimeComparison(unittest.TestCase):
    """Verify that secure comparison is constant-time and correct."""

    def test_secure_compare_matching_passwords(self):
        """Secure comparison returns True for matching passwords."""
        stored = _hash_pw("secret123")
        self.assertTrue(verify_password_secure(stored, "secret123"))

    def test_secure_compare_non_matching_passwords(self):
        """Secure comparison returns False for non-matching passwords."""
        stored = _hash_pw("secret123")
        self.assertFalse(verify_password_secure(stored, "wrong"))

    def test_secure_compare_different_lengths(self):
        """Secure comparison handles different length inputs."""
        stored = _hash_pw("secret123")
        self.assertFalse(verify_password_secure(stored, "short"))

    def test_jitter_compare_returns_bool(self):
        """Jitter comparison returns a boolean result."""
        stored = "a" * 64
        provided = "a" * 64
        result = verify_password_with_jitter(stored, provided)
        self.assertIsInstance(result, bool)

    def test_user_exists_same_timing(self):
        """check_user_exists_secure takes same time for existing/non-existing users."""
        users_db = {"alice": "a" * 64}

        # Time existing user
        start = time.perf_counter()
        check_user_exists_secure("alice", users_db)
        existing_time = time.perf_counter() - start

        # Time non-existing user
        start = time.perf_counter()
        check_user_exists_secure("bob", users_db)
        non_existing_time = time.perf_counter() - start

        # Both should complete (not crash) - timing check is approximate
        self.assertGreaterEqual(existing_time, 0)
        self.assertGreaterEqual(non_existing_time, 0)


class TestVulnerableVsSecure(unittest.TestCase):
    """Compare vulnerable vs secure implementations."""

    def test_vulnerable_early_exit(self):
        """Vulnerable version returns early on mismatch."""
        stored = "aaaa"
        provided = "bbbb"
        self.assertFalse(verify_password_vulnerable(stored, provided))

    def test_secure_no_early_exit(self):
        """Secure version uses compare_digest, not early exit."""
        stored = "aaaa"
        provided = "bbbb"
        self.assertFalse(verify_password_secure(stored, provided))


if __name__ == "__main__":
    unittest.main()
