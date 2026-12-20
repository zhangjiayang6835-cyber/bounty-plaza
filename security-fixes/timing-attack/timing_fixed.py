"""Secure password verification - constant-time comparison."""

import hashlib
import secrets
import time

# Fixed delay to mask timing differences between existing/non-existing users
FIXED_DELAY_SECONDS = 0.05


def verify_password_secure(stored_hash: str, provided_password: str) -> bool:
    """Secure: uses constant-time comparison via secrets.compare_digest().

    secrets.compare_digest() compares two strings in constant time,
    preventing timing attacks that could recover the password.
    """
    provided_hash = hashlib.sha256(provided_password.encode()).hexdigest()
    return secrets.compare_digest(stored_hash, provided_hash)


def check_user_exists_secure(username: str, users_db: dict) -> bool:
    """Secure: always performs password comparison regardless of user existence.

    Prevents user enumeration by ensuring the same code path and timing
    for both existing and non-existing users.
    """
    # Always hash a password and compare, even if user doesn't exist
    dummy_hash = hashlib.sha256(b"dummy").hexdigest()

    if username in users_db:
        stored_hash = users_db[username]
    else:
        stored_hash = dummy_hash

    # Constant-time comparison regardless of user existence
    result = secrets.compare_digest(stored_hash, hashlib.sha256(b"any_password").hexdigest())

    # Fixed delay to mask any remaining timing differences
    time.sleep(FIXED_DELAY_SECONDS)

    return result


def verify_password_with_jitter(stored_hash: str, provided_password: str) -> bool:
    """Secure: constant-time comparison with random jitter.

    Adds random delay jitter to prevent precise timing measurements
    even on systems with high-resolution timers.
    """
    provided_hash = hashlib.sha256(provided_password.encode()).hexdigest()

    # Constant-time comparison
    match = secrets.compare_digest(stored_hash, provided_hash)

    # Random jitter: 0-10ms additional delay
    jitter = secrets.randbelow(10) / 1000.0
    time.sleep(jitter)

    return match
