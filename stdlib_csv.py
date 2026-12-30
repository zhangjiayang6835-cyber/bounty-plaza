"""Reproducible CSV serialization with typed fields and exact escaping.

Implements the ``generate`` / ``generate_dict`` contract used for settlement
exports: deterministic column order, explicit handling of missing optional
fields, RFC-4180 style quoting, and a single trailing newline.
"""

from typing import Any, Dict, List, Sequence

DEFAULT_DELIMITER = ","
QUOTE = '"'
LINE_BREAK = "\n"


def escape_field(value: Any, delimiter: str = DEFAULT_DELIMITER) -> str:
    """Return ``value`` escaped for CSV under ``delimiter``."""
    text = str(value)
    if delimiter in text or QUOTE in text or LINE_BREAK in text:
        return QUOTE + text.replace(QUOTE, QUOTE + QUOTE) + QUOTE
    return text


def generate(rows: Sequence[Sequence[Any]], delimiter: str = DEFAULT_DELIMITER) -> str:
    """Serialize ``rows`` into a CSV string with one trailing newline."""
    lines = [
        delimiter.join(escape_field(field, delimiter) for field in row)
        for row in rows
    ]
    return LINE_BREAK.join(lines) + LINE_BREAK


def generate_dict(
    records: Sequence[Dict[str, Any]],
    headers: Sequence[str],
    delimiter: str = DEFAULT_DELIMITER,
) -> str:
    """Serialize ``records`` into CSV following ``headers`` order."""
    rows: List[Sequence[Any]] = [list(headers)]
    for record in records:
        rows.append([record[header] if header in record else "" for header in headers])
    return generate(rows, delimiter)
