"""Dataset profiling service."""

from typing import Any

import numpy as np
import pandas as pd

DATE_NAME_HINTS = ("date", "time", "timestamp", "created", "updated")


def _infer_column_type(series: pd.Series, column_name: str) -> str:
    """Infer a human-readable column type."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        if pd.api.types.is_integer_dtype(series):
            return "integer"
        return "float"
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if _is_likely_date_column(series, column_name):
        return "datetime"
    return "string"


def _is_likely_date_column(series: pd.Series, column_name: str) -> bool:
    """Conservatively detect date-like object columns."""
    name_lower = column_name.lower()
    if not any(hint in name_lower for hint in DATE_NAME_HINTS):
        return False
    if series.dropna().empty:
        return False
    sample = series.dropna().head(20)
    try:
        parsed = pd.to_datetime(sample, errors="coerce", utc=False)
        valid_ratio = parsed.notna().sum() / len(sample)
        return valid_ratio >= 0.8
    except (ValueError, TypeError):
        return False


def _safe_float(value: Any) -> float | None:
    """Convert value to float if possible."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _profile_column(df: pd.DataFrame, column: str) -> dict[str, Any]:
    """Profile a single column."""
    series = df[column]
    non_null = series.dropna()
    row_count = len(series)
    null_count = int(series.isna().sum())
    unique_count = int(series.nunique(dropna=True))
    inferred_type = _infer_column_type(series, column)

    profile: dict[str, Any] = {
        "name": column,
        "inferred_type": inferred_type,
        "null_count": null_count,
        "null_percentage": round((null_count / row_count) * 100, 2) if row_count else 0.0,
        "unique_count": unique_count,
        "unique_percentage": round((unique_count / row_count) * 100, 2) if row_count else 0.0,
        "min_value": None,
        "max_value": None,
        "mean": None,
        "median": None,
        "std": None,
        "p25": None,
        "p75": None,
        "top_values": [],
        "min_date": None,
        "max_date": None,
    }

    if inferred_type in ("integer", "float"):
        numeric = pd.to_numeric(series, errors="coerce")
        profile["min_value"] = _safe_float(numeric.min())
        profile["max_value"] = _safe_float(numeric.max())
        profile["mean"] = _safe_float(numeric.mean())
        profile["median"] = _safe_float(numeric.median())
        profile["std"] = _safe_float(numeric.std())
        profile["p25"] = _safe_float(numeric.quantile(0.25))
        profile["p75"] = _safe_float(numeric.quantile(0.75))
    elif inferred_type == "datetime":
        if pd.api.types.is_datetime64_any_dtype(series):
            dates = series
        else:
            dates = pd.to_datetime(series, errors="coerce")
        valid = dates.dropna()
        if not valid.empty:
            profile["min_date"] = str(valid.min())
            profile["max_date"] = str(valid.max())
    else:
        if not non_null.empty:
            counts = non_null.astype(str).value_counts().head(5)
            profile["top_values"] = [
                {"value": str(val), "count": int(cnt)}
                for val, cnt in counts.items()
            ]

    return profile


class DatasetProfiler:
    """Profiles dataset structure and column statistics."""

    @staticmethod
    def profile(df: pd.DataFrame) -> dict[str, Any]:
        """Return structured profiling results for a DataFrame."""
        row_count = len(df)
        duplicate_count = int(df.duplicated().sum())
        duplicate_pct = round((duplicate_count / row_count) * 100, 2) if row_count else 0.0

        columns = [_profile_column(df, col) for col in df.columns]

        return {
            "row_count": row_count,
            "column_count": len(df.columns),
            "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
            "duplicate_row_count": duplicate_count,
            "duplicate_row_percentage": duplicate_pct,
            "columns": columns,
        }
