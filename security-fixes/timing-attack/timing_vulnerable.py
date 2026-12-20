"""Vulnerable password verification - timing attack susceptible."""

import hashlib


def verify_password_vulnerable(stored_hash: str, provided_password: str) -> bool:
    """Vulnerable: uses character-by-character comparison with early exit.

    An attacker can measure response times to determine how many
    leading characters match, enabling a timing attack to recover
    the password one character at a time.
    """
    provided_hash = hashlib.sha256(provided_password.encode()).hexdigest()

    # VULNERABLE: early exit on first mismatch leaks timing info
    for i in range(min(len(stored_hash), len(provided_hash))):
        if stored_hash[i] != provided_hash[i]:
            return False
    return len(stored_hash) == len(provided_hash)


def check_user_exists_vulnerable(username: str, users_db: dict) -> bool:
    """Vulnerable: different response time for existing vs non-existing users.

    Existing users trigger password comparison (takes time),
    non-existing users return immediately. Enables user enumeration.
    """
    if username not in users_db:
        return False
    return verify_password_vulnerable(
        users_db[username], "any_password"
    )
