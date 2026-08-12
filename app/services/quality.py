"""Data quality analysis service."""

import re
from typing import Any

import pandas as pd

QUANTITY_NAME_PATTERN = re.compile(
    r"(quantity|count|units|age|qty)", re.IGNORECASE
)
REVENUE_NAME_PATTERN = re.compile(
    r"(revenue|price|amount|cost|sales)", re.IGNORECASE
)


def _interpret_score(score: float) -> str:
    """Return human-readable quality interpretation."""
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 60:
        return "Needs Attention"
    return "Poor"


class DataQualityService:
    """Performs deterministic data-quality checks."""

    @staticmethod
    def analyze(df: pd.DataFrame) -> dict[str, Any]:
        """Analyze DataFrame quality and return structured results."""
        issues: list[dict[str, Any]] = []
        row_count = len(df)
        total_cells = row_count * len(df.columns) if len(df.columns) else 0
        null_cells = int(df.isna().sum().sum()) if total_cells else 0
        completeness = (
            round(((total_cells - null_cells) / total_cells) * 100, 2)
            if total_cells
            else 100.0
        )

        # A. Completeness
        for col in df.columns:
            null_count = int(df[col].isna().sum())
            if row_count == 0:
                continue
            null_pct = (null_count / row_count) * 100
            if null_pct <= 5:
                continue
            severity = "warning" if null_pct <= 20 else "critical"
            issues.append(
                {
                    "category": "completeness",
                    "column": col,
                    "severity": severity,
                    "message": (
                        f"Column '{col}' has {null_pct:.1f}% missing values "
                        f"({null_count} of {row_count} rows)."
                    ),
                }
            )

        # B. Duplicates
        duplicate_count = int(df.duplicated().sum())
        duplicate_pct = (
            round((duplicate_count / row_count) * 100, 2) if row_count else 0.0
        )
        if duplicate_count > 0:
            issues.append(
                {
                    "category": "duplicates",
                    "column": None,
                    "severity": "warning" if duplicate_pct <= 10 else "critical",
                    "message": (
                        f"Found {duplicate_count} duplicate rows "
                        f"({duplicate_pct:.1f}% of dataset)."
                    ),
                }
            )

        # C. Constant columns
        for col in df.columns:
            non_null = df[col].dropna()
            if non_null.empty:
                continue
            if non_null.nunique() == 1:
                issues.append(
                    {
                        "category": "constant_column",
                        "column": col,
                        "severity": "warning",
                        "message": (
                            f"Column '{col}' has only one distinct value."
                        ),
                    }
                )

        # D. High cardinality
        for col in df.columns:
            series = df[col]
            if pd.api.types.is_numeric_dtype(series):
                continue
            non_null_count = series.notna().sum()
            if non_null_count == 0:
                continue
            unique_ratio = series.nunique(dropna=True) / non_null_count
            if unique_ratio >= 0.95 and non_null_count >= 10:
                issues.append(
                    {
                        "category": "high_cardinality",
                        "column": col,
                        "severity": "info",
                        "message": (
                            f"Column '{col}' appears to be a high-cardinality "
                            f"identifier ({unique_ratio * 100:.1f}% unique)."
                        ),
                    }
                )

        # E. Numeric validity
        for col in df.columns:
            if not pd.api.types.is_numeric_dtype(df[col]):
                continue
            numeric = pd.to_numeric(df[col], errors="coerce")
            negatives = numeric[numeric < 0]
            if negatives.empty:
                continue
            if QUANTITY_NAME_PATTERN.search(col):
                issues.append(
                    {
                        "category": "numeric_validity",
                        "column": col,
                        "severity": "warning",
                        "message": (
                            f"Column '{col}' contains {len(negatives)} negative "
                            f"values but name suggests a non-negative quantity."
                        ),
                    }
                )
            elif REVENUE_NAME_PATTERN.search(col):
                issues.append(
                    {
                        "category": "numeric_validity",
                        "column": col,
                        "severity": "warning",
                        "message": (
                            f"Column '{col}' contains {len(negatives)} negative "
                            f"financial values — verify if refunds or adjustments."
                        ),
                    }
                )

        # F. Empty columns
        for col in df.columns:
            non_null = df[col].dropna()
            if non_null.empty:
                issues.append(
                    {
                        "category": "empty_column",
                        "column": col,
                        "severity": "critical",
                        "message": f"Column '{col}' contains no values.",
                    }
                )
            elif non_null.astype(str).str.strip().eq("").all():
                issues.append(
                    {
                        "category": "empty_column",
                        "column": col,
                        "severity": "critical",
                        "message": f"Column '{col}' contains only blank values.",
                    }
                )

        # G. Type consistency
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                continue
            series = df[col].dropna().astype(str)
            if series.empty:
                continue
            numeric_mask = series.str.match(r"^-?\d+(\.\d+)?$")
            mixed_ratio = numeric_mask.mean()
            if 0.1 < mixed_ratio < 0.9:
                issues.append(
                    {
                        "category": "type_consistency",
                        "column": col,
                        "severity": "warning",
                        "message": (
                            f"Column '{col}' has mixed numeric and non-numeric "
                            f"string values."
                        ),
                    }
                )

        quality_score = DataQualityService._calculate_score(
            completeness, duplicate_pct, issues
        )

        return {
            "quality_score": quality_score,
            "interpretation": _interpret_score(quality_score),
            "completeness_percentage": completeness,
            "duplicate_count": duplicate_count,
            "duplicate_percentage": duplicate_pct,
            "issues": issues,
        }

    @staticmethod
    def _calculate_score(
        completeness: float,
        duplicate_pct: float,
        issues: list[dict[str, Any]],
    ) -> float:
        """Calculate a simple explainable quality score from 0-100."""
        score = 100.0

        missing_penalty = max(0.0, 100.0 - completeness) * 0.5
        score -= missing_penalty

        score -= min(duplicate_pct * 0.5, 20.0)

        for issue in issues:
            severity = issue["severity"]
            category = issue["category"]
            if severity == "critical":
                score -= 10.0 if category == "empty_column" else 5.0
            elif severity == "warning":
                score -= 3.0
            elif severity == "info":
                score -= 0.5

        return round(max(0.0, min(100.0, score)), 1)
