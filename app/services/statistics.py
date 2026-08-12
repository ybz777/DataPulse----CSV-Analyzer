"""Statistical analysis service."""

from typing import Any

import numpy as np
import pandas as pd

from app.config import MAX_NUMERIC_COLUMNS_FOR_CORRELATION

MIN_CORRELATION_ROWS = 5


def _safe_round(value: Any, digits: int = 4) -> float | None:
    """Round numeric value safely."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    try:
        return round(float(value), digits)
    except (TypeError, ValueError):
        return None


class StatisticsService:
    """Performs dataset-level statistical analysis."""

    @staticmethod
    def analyze(df: pd.DataFrame) -> dict[str, Any]:
        """Return statistical summaries and insights."""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        numeric_stats: dict[str, dict[str, float | None]] = {}

        for col in numeric_cols:
            series = pd.to_numeric(df[col], errors="coerce").dropna()
            if series.empty:
                continue
            numeric_stats[col] = {
                "mean": _safe_round(series.mean()),
                "median": _safe_round(series.median()),
                "std": _safe_round(series.std()),
                "min": _safe_round(series.min()),
                "max": _safe_round(series.max()),
                "p25": _safe_round(series.quantile(0.25)),
                "p50": _safe_round(series.quantile(0.50)),
                "p75": _safe_round(series.quantile(0.75)),
                "p95": _safe_round(series.quantile(0.95)),
            }

        insights: list[str] = []
        if numeric_stats:
            largest_mean_col = max(
                numeric_stats,
                key=lambda c: numeric_stats[c]["mean"] or float("-inf"),
            )
            insights.append(
                f"Largest mean among numeric columns: '{largest_mean_col}' "
                f"(mean={numeric_stats[largest_mean_col]['mean']})."
            )

            highest_var_col = max(
                numeric_stats,
                key=lambda c: numeric_stats[c]["std"] or float("-inf"),
            )
            insights.append(
                f"Highest variance column: '{highest_var_col}' "
                f"(std={numeric_stats[highest_var_col]['std']})."
            )

        # Most common categorical value
        cat_cols = [
            c
            for c in df.columns
            if c not in numeric_cols and not pd.api.types.is_datetime64_any_dtype(df[c])
        ]
        for col in cat_cols:
            non_null = df[col].dropna()
            if non_null.empty:
                continue
            top = non_null.astype(str).value_counts().head(1)
            if not top.empty:
                val, cnt = top.index[0], int(top.iloc[0])
                insights.append(
                    f"Most common value in '{col}': '{val}' ({cnt} occurrences)."
                )
                break

        correlations, strongest = StatisticsService._compute_correlations(df, numeric_cols)

        if strongest:
            insights.append(
                f"Strongest numeric correlation: '{strongest['column_a']}' vs "
                f"'{strongest['column_b']}' (r={strongest['correlation']})."
            )

        return {
            "numeric_columns": numeric_stats,
            "insights": insights,
            "correlations": correlations,
            "strongest_correlation": strongest,
        }

    @staticmethod
    def _compute_correlations(
        df: pd.DataFrame, numeric_cols: list[str]
    ) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
        """Compute pairwise correlations for numeric columns."""
        if len(numeric_cols) < 2:
            return [], None

        cols = numeric_cols[:MAX_NUMERIC_COLUMNS_FOR_CORRELATION]
        numeric_df = df[cols].apply(pd.to_numeric, errors="coerce").dropna()

        if len(numeric_df) < MIN_CORRELATION_ROWS:
            return [], None

        corr_matrix = numeric_df.corr()
        pairs: list[dict[str, Any]] = []
        strongest: dict[str, Any] | None = None
        max_abs = -1.0

        for i, col_a in enumerate(cols):
            for col_b in cols[i + 1 :]:
                value = corr_matrix.loc[col_a, col_b]
                if np.isnan(value):
                    continue
                entry = {
                    "column_a": col_a,
                    "column_b": col_b,
                    "correlation": _safe_round(value),
                }
                pairs.append(entry)
                abs_val = abs(float(value))
                if abs_val > max_abs:
                    max_abs = abs_val
                    strongest = entry

        return pairs, strongest
