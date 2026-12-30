"""Tests for reproducible CSV settlement exports."""

import stdlib_csv


def test_pinned_vector():
    headers = ["order_id", "amount_cny", "memo"]
    records = [
        {"memo": 'coffee, "latte"', "amount_cny": "19.90", "order_id": "000042"},
        {"order_id": "000043", "amount_cny": "5.00"},
    ]
    expected = 'order_id,amount_cny,memo\n000042,19.90,"coffee, ""latte"""\n000043,5.00,\n'
    assert stdlib_csv.generate_dict(records, headers, ",") == expected


def test_key_order_independent():
    headers = ["order_id", "amount_cny"]
    a = stdlib_csv.generate_dict([{"order_id": "1", "amount_cny": "2.00"}], headers, ",")
    b = stdlib_csv.generate_dict([{"amount_cny": "2.00", "order_id": "1"}], headers, ",")
    assert a == b == "order_id,amount_cny\n1,2.00\n"


def test_missing_field_keeps_columns():
    assert stdlib_csv.generate_dict([{"order_id": "7"}], ["order_id", "memo"], ",") == "order_id,memo\n7,\n"


def test_escape_field_delimiter_quote_newline():
    assert stdlib_csv.escape_field("plain") == "plain"
    assert stdlib_csv.escape_field("a,b") == '"a,b"'
    assert stdlib_csv.escape_field('say "hi"') == '"say ""hi"""'
    assert stdlib_csv.escape_field("l1\nl2") == '"l1\nl2"'


def test_custom_delimiter():
    assert stdlib_csv.generate_dict([{"a": "x", "b": "y"}], ["a", "b"], "\t") == "a\tb\nx\ty\n"
