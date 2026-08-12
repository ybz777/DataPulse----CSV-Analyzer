"""Tests for CSV ingestion service."""

import pytest

from app.services.ingestion import IngestionError, load_csv, sanitize_filename, validate_upload


def test_valid_csv():
    content = b"name,age,city\nAlice,30,NYC\nBob,25,LA\n"
    df = load_csv(content)
    assert len(df) == 2
    assert list(df.columns) == ["name", "age", "city"]


def test_empty_csv():
    with pytest.raises(IngestionError, match="empty"):
        load_csv(b"")


def test_malformed_csv():
    content = b'name,age\n"unclosed quote,30\n'
    with pytest.raises(IngestionError):
        load_csv(content)


def test_unsupported_extension():
    with pytest.raises(IngestionError, match="Unsupported"):
        validate_upload("data.xlsx", b"some content")


def test_sanitize_filename():
    assert sanitize_filename("../../etc/passwd") == "passwd"
    assert sanitize_filename("my data.csv") == "my_data.csv"


def test_headers_only_csv():
    with pytest.raises(IngestionError, match="no rows"):
        load_csv(b"name,age,city\n")
