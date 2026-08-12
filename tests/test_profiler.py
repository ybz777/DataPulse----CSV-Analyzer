"""Tests for dataset profiler."""

import pytest
import pandas as pd

from app.services.profiler import DatasetProfiler


def test_row_and_column_count():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    result = DatasetProfiler.profile(df)
    assert result["row_count"] == 3
    assert result["column_count"] == 2


def test_null_detection():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", None]})
    result = DatasetProfiler.profile(df)
    col_a = next(c for c in result["columns"] if c["name"] == "a")
    assert col_a["null_count"] == 1
    assert col_a["null_percentage"] == pytest.approx(33.33, abs=0.1)


def test_numeric_statistics():
    df = pd.DataFrame({"value": [10, 20, 30, 40, 50]})
    result = DatasetProfiler.profile(df)
    col = result["columns"][0]
    assert col["inferred_type"] in ("integer", "float")
    assert col["min_value"] == 10
    assert col["max_value"] == 50
    assert col["mean"] == 30


def test_categorical_profiling():
    df = pd.DataFrame({"category": ["A", "B", "A", "C", "A"]})
    result = DatasetProfiler.profile(df)
    col = result["columns"][0]
    assert col["inferred_type"] == "string"
    assert col["unique_count"] == 3
    assert len(col["top_values"]) > 0
    assert col["top_values"][0]["value"] == "A"


def test_duplicate_rows():
    df = pd.DataFrame({"a": [1, 1, 2]})
    result = DatasetProfiler.profile(df)
    assert result["duplicate_row_count"] == 1
