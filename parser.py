"""
Independent test fixtures and parser for bounty-plaza #494
"""
import pytest
from datetime import datetime


class LogParser:
    """Simple robust log parser."""
    
    @staticmethod
    def parse_line(line: str):
        if not line or not line.strip():
            return None
        parts = line.split(" ", 3)
        if len(parts) < 3:
            return {"raw": line, "valid": False}
        
        date_str, time_str, level = parts[0], parts[1], parts[2]
        message = parts[3] if len(parts) > 3 else ""
        
        try:
            timestamp = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return {"raw": line, "valid": False}
            
        return {
            "timestamp": timestamp,
            "level": level,
            "message": message,
            "valid": True
        }


@pytest.fixture
def log_parser():
    return LogParser()


@pytest.fixture
def sample_logs():
    return [
        "2024-01-15 10:30:45 INFO Server started successfully",
        "2024-01-15 10:31:00 ERROR Database connection lost",
        "2024-01-15 10:31:10 WARNING High memory usage",
    ]


def test_parser_valid(log_parser, sample_logs):
    parsed = log_parser.parse_line(sample_logs[0])
    assert parsed["valid"] is True
    assert parsed["level"] == "INFO"
    assert "Server started" in parsed["message"]


def test_parser_invalid(log_parser):
    parsed = log_parser.parse_line("invalid log line format")
    assert parsed["valid"] is False
