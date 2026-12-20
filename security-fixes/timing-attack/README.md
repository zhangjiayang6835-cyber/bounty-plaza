# Timing Attack Fix — Password Verification

## Vulnerability

The original password verification used character-by-character comparison with early exit (`timing_vulnerable.py`). This is susceptible to timing attacks:

1. **Early exit**: Comparison returns on first mismatched character, leaking how many leading characters match.
2. **User enumeration**: Existing users trigger password comparison (measurable time), non-existing users return immediately.
3. **Timing side channel**: Different inputs produce different execution times, enabling password recovery.

## Fix

The secure implementation (`timing_fixed.py`) addresses all three issues:

1. **`secrets.compare_digest()`**: Constant-time string comparison that always compares all characters.
2. **Uniform code path**: Both existing and non-existing users go through the same comparison logic.
3. **Fixed delay**: `time.sleep(0.05)` masks residual timing differences.
4. **Random jitter**: Optional `verify_password_with_jitter()` adds 0-10ms random delay to prevent precise timing measurements.

## Files

| File | Purpose |
|------|---------|
| `timing_vulnerable.py` | Original vulnerable implementation (reference only) |
| `timing_fixed.py` | Secure constant-time comparison |
| `test_timing_attack.py` | Unit tests |
| `README.md` | This document |

## Usage

```python
from timing_fixed import verify_password_secure, verify_password_with_jitter

# Basic secure comparison
result = verify_password_secure(stored_hash, provided_password)

# With random jitter for high-security environments
result = verify_password_with_jitter(stored_hash, provided_password)
```

## Running Tests

```bash
python -m pytest test_timing_attack.py -v
# or
python test_timing_attack.py
```
