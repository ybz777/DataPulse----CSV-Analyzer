"""Anomaly detection service using IQR method."""

from typing import Any

import numpy as np
import pandas as pd

from app.config import ANOMALY_EXAMPLE_LIMIT

MIN_OBSERVATIONS = 10


class AnomalyDetector:
    """Detects outliers in numeric columns using the IQR method."""

    @staticmethod
    def detect(df: pd.DataFrame) -> dict[str, Any]:
        """Return outlier analysis for numeric columns."""
        results: list[dict[str, Any]] = []
        total_outliers = 0

        numeric_cols = df.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            series = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(series) < MIN_OBSERVATIONS:
                continue

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1

            if iqr == 0:
                continue

            lower = float(q1 - 1.5 * iqr)
            upper = float(q3 + 1.5 * iqr)
            mask = (series < lower) | (series > upper)
            outlier_count = int(mask.sum())

            if outlier_count == 0:
                continue

            outlier_pct = round((outlier_count / len(series)) * 100, 2)
            total_outliers += outlier_count

            outlier_values = series[mask].head(ANOMALY_EXAMPLE_LIMIT)
            examples = [
                {"row_index": int(idx), "value": float(val)}
                for idx, val in outlier_values.items()
            ]

            results.append(
                {
                    "column": col,
                    "outlier_count": outlier_count,
                    "outlier_percentage": outlier_pct,
                    "lower_bound": round(lower, 4),
                    "upper_bound": round(upper, 4),
                    "examples": examples,
                }
            )

        return {
            "columns": results,
            "total_outliers": total_outliers,
        }
