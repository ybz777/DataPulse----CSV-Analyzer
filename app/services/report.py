"""Report generation service."""

from typing import Any


class ReportGenerator:
    """Combines analysis outputs into a comprehensive report."""

    @staticmethod
    def generate(
        profile: dict[str, Any],
        quality: dict[str, Any],
        statistics: dict[str, Any],
        anomalies: dict[str, Any],
        filename: str,
    ) -> dict[str, Any]:
        """Build a full report from analysis components."""
        overview = {
            "filename": filename,
            "row_count": profile["row_count"],
            "column_count": profile["column_count"],
            "duplicate_row_count": profile["duplicate_row_count"],
            "duplicate_row_percentage": profile["duplicate_row_percentage"],
            "memory_usage_bytes": profile["memory_usage_bytes"],
            "quality_score": quality["quality_score"],
            "quality_interpretation": quality["interpretation"],
        }

        recommendations = ReportGenerator._build_recommendations(
            quality, profile, anomalies
        )

        return {
            "overview": overview,
            "quality": quality,
            "profile": profile,
            "statistics": statistics,
            "anomalies": anomalies,
            "recommendations": recommendations,
        }

    @staticmethod
    def _build_recommendations(
        quality: dict[str, Any],
        profile: dict[str, Any],
        anomalies: dict[str, Any],
    ) -> list[str]:
        """Generate deterministic recommendations from detected issues."""
        recommendations: list[str] = []
        categories_seen: set[str] = set()

        for issue in quality["issues"]:
            cat = issue["category"]
            if cat in categories_seen:
                continue

            if cat == "duplicates":
                recommendations.append(
                    "Investigate duplicate records before downstream aggregation."
                )
                categories_seen.add(cat)
            elif cat == "completeness":
                recommendations.append(
                    "Review upstream data collection or define an explicit "
                    "missing-value strategy."
                )
                categories_seen.add(cat)
            elif cat == "empty_column":
                recommendations.append(
                    "Remove or populate empty columns before using this dataset."
                )
                categories_seen.add(cat)
            elif cat == "constant_column":
                recommendations.append(
                    "Consider dropping constant columns that provide no analytical value."
                )
                categories_seen.add(cat)
            elif cat == "type_consistency":
                recommendations.append(
                    "Standardize mixed-type columns to a single data type."
                )
                categories_seen.add(cat)
            elif cat == "numeric_validity":
                recommendations.append(
                    "Validate suspicious numeric values against business rules."
                )
                categories_seen.add(cat)

        if anomalies.get("total_outliers", 0) > 0:
            recommendations.append(
                "Review identified outliers before using these columns for "
                "modeling or aggregate reporting."
            )

        if profile["duplicate_row_percentage"] > 5:
            if "duplicates" not in categories_seen:
                recommendations.append(
                    "Investigate duplicate records before downstream aggregation."
                )

        if quality["quality_score"] >= 90:
            recommendations.append(
                "Dataset quality is strong — proceed with exploratory analysis."
            )
        elif quality["quality_score"] < 60:
            recommendations.append(
                "Address critical quality issues before relying on this dataset "
                "for decision-making."
            )

        if not recommendations:
            recommendations.append(
                "No major issues detected. Continue with standard validation checks."
            )

        return recommendations
