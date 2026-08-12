"""Tests for anomaly detection service."""

import pandas as pd

from app.services.anomaly import AnomalyDetector


def test_iqr_detection():
    data = list(range(1, 21)) + [100]
    df = pd.DataFrame({"value": data})
    result = AnomalyDetector.detect(df)
    assert result["total_outliers"] >= 1
    assert len(result["columns"]) >= 1
    col = result["columns"][0]
    assert col["column"] == "value"
    assert col["outlier_count"] >= 1


def test_no_anomalies():
    df = pd.DataFrame({"value": [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]})
    result = AnomalyDetector.detect(df)
    assert result["total_outliers"] == 0
    assert len(result["columns"]) == 0


def test_insufficient_data():
    df = pd.DataFrame({"value": [1, 2, 3]})
    result = AnomalyDetector.detect(df)
    assert result["total_outliers"] == 0
