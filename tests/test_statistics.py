"""Tests for statistical analysis service."""

import pandas as pd

from app.services.statistics import StatisticsService


def test_numeric_statistics():
    df = pd.DataFrame({"value": [10, 20, 30, 40, 50]})
    result = StatisticsService.analyze(df)
    stats = result["numeric_columns"]["value"]
    assert stats["mean"] == 30
    assert stats["median"] == 30
    assert stats["min"] == 10
    assert stats["max"] == 50
    assert stats["p95"] is not None


def test_correlation_handling():
    df = pd.DataFrame({
        "a": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "b": [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
    })
    result = StatisticsService.analyze(df)
    assert result["strongest_correlation"] is not None
    assert result["strongest_correlation"]["correlation"] == 1.0


def test_small_dataset_no_correlation():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    result = StatisticsService.analyze(df)
    assert result["strongest_correlation"] is None


def test_no_numeric_columns():
    df = pd.DataFrame({"name": ["Alice", "Bob"]})
    result = StatisticsService.analyze(df)
    assert result["numeric_columns"] == {}
