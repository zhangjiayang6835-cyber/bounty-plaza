"""Independent log parser fixtures for bounty-plaza #494.

Provides reusable sample log entries and a tiny parser helper so other
workers/projects can import consistent test data without depending on
external services. Safe, non-destructive, public-domain sample data.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional


# Sample application log lines (public-domain synthetic data).
SAMPLE_LOG_LINES: List[str] = [
    "2026-12-01 10:15:02 INFO  app.main - Server started on port 8080",
    "2026-12-01 10:15:05 WARN  app.auth - Failed login for user=guest from 10.0.0.5",
    "2026-12-01 10:15:07 ERROR app.db - Connection refused to postgres://db.internal:5432",
    "2026-12-01 10:15:09 INFO  app.main - Health check OK",
    "2026-12-01 10:15:12 ERROR app.worker - Task #42 failed after 3 retries",
    "2026-12-01 10:15:15 INFO  app.worker - Task #43 completed in 1.23s",
    "2026-12-01 10:15:18 WARN  app.auth - Rate limit approaching for user=api_user",
    "2026-12-01 10:15:20 ERROR app.db - Query timeout: SELECT * FROM events",
]

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR", "FATAL")


@dataclass
class LogEntry:
    timestamp: str
    level: str
    module: str
    message: str


_LINE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(DEBUG|INFO|WARN|ERROR|FATAL)\s+"
    r"(\S+)\s*-?\s*(.*)$"
)


def parse_log_line(line: str) -> Optional[LogEntry]:
    """Parse a single application log line into a LogEntry.

    Expected format: "YYYY-MM-DD HH:MM:SS LEVEL module - message"
    Returns None if the line does not match the expected format.
    """
    line = line.rstrip()
    m = _LINE_RE.match(line)
    if not m:
        return None
    timestamp, level, module, message = m.group(1), m.group(2), m.group(3), m.group(4)
    return LogEntry(timestamp=timestamp, level=level, module=module, message=message.strip())


def parse_logs(text: str) -> List[LogEntry]:
    """Parse multiline log text into a list of LogEntry objects."""
    entries: List[LogEntry] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        entry = parse_log_line(line)
        if entry is not None:
            entries.append(entry)
    return entries


def count_by_level(entries: List[LogEntry]) -> dict:
    """Count log entries by severity level."""
    counts: dict = {}
    for entry in entries:
        counts[entry.level] = counts.get(entry.level, 0) + 1
    return counts
