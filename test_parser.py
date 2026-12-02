"""Unit tests for bounty-plaza #494 log parser fixtures."""

from __future__ import annotations

import pytest
from fixtures import (
    LogEntry,
    SAMPLE_LOG_LINES,
    count_by_level,
    parse_log_line,
    parse_logs,
)


def test_parse_valid_line():
    line = "2026-12-01 10:15:02 INFO  app.main - Server started on port 8080"
    entry = parse_log_line(line)
    assert entry is not None
    assert entry.timestamp == "2026-12-01 10:15:02"
    assert entry.level == "INFO"
    assert entry.module == "app.main"
    assert entry.message == "Server started on port 8080"


def test_parse_invalid_line():
    assert parse_log_line("INVALID LOG LINE FORMAT") is None
    assert parse_log_line("") is None


def test_parse_logs_and_counts():
    text = "\n".join(SAMPLE_LOG_LINES)
    entries = parse_logs(text)
    assert len(entries) == len(SAMPLE_LOG_LINES)

    counts = count_by_level(entries)
    assert counts.get("INFO", 0) == 3
    assert counts.get("WARN", 0) == 2
    assert counts.get("ERROR", 0) == 3
