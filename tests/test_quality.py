"""Tests for data quality service."""

import pandas as pd

from app.services.quality import DataQualityService


def test_duplicate_detection():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    result = DataQualityService.analyze(df)
    assert result["duplicate_count"] == 1
    dup_issues = [i for i in result["issues"] if i["category"] == "duplicates"]
    assert len(dup_issues) == 1


def test_missing_values():
    df = pd.DataFrame({"a": [1, None, None, None, None]})
    result = DataQualityService.analyze(df)
    completeness_issues = [i for i in result["issues"] if i["category"] == "completeness"]
    assert len(completeness_issues) == 1
    assert completeness_issues[0]["severity"] == "critical"


def test_constant_column():
    df = pd.DataFrame({"a": [5, 5, 5], "b": [1, 2, 3]})
    result = DataQualityService.analyze(df)
    const_issues = [i for i in result["issues"] if i["category"] == "constant_column"]
    assert len(const_issues) == 1
    assert const_issues[0]["column"] == "a"


def test_quality_score_range():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    result = DataQualityService.analyze(df)
    assert 0 <= result["quality_score"] <= 100
    assert result["interpretation"] in ("Excellent", "Good", "Needs Attention", "Poor")


def test_issue_severity_levels():
    df = pd.DataFrame({"age": [25, -5, 30]})
    result = DataQualityService.analyze(df)
    severities = {i["severity"] for i in result["issues"]}
    assert severities.issubset({"info", "warning", "critical"})
