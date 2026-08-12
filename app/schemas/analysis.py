"""Pydantic schemas for analysis results."""

from typing import Any

from pydantic import BaseModel, Field


class ColumnProfile(BaseModel):
    """Profile for a single column."""

    name: str
    inferred_type: str
    null_count: int
    null_percentage: float
    unique_count: int
    unique_percentage: float
    min_value: float | str | None = None
    max_value: float | str | None = None
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    p25: float | None = None
    p75: float | None = None
    top_values: list[dict[str, Any]] = Field(default_factory=list)
    min_date: str | None = None
    max_date: str | None = None


class DatasetProfile(BaseModel):
    """Dataset-level profiling result."""

    row_count: int
    column_count: int
    memory_usage_bytes: int
    duplicate_row_count: int
    duplicate_row_percentage: float
    columns: list[ColumnProfile]


class QualityIssue(BaseModel):
    """A single data-quality issue."""

    category: str
    column: str | None = None
    severity: str
    message: str


class QualityResult(BaseModel):
    """Data-quality analysis result."""

    quality_score: float
    interpretation: str
    completeness_percentage: float
    duplicate_count: int
    duplicate_percentage: float
    issues: list[QualityIssue]


class StatisticsResult(BaseModel):
    """Statistical analysis result."""

    numeric_columns: dict[str, dict[str, float | None]]
    insights: list[str]
    correlations: list[dict[str, Any]] = Field(default_factory=list)
    strongest_correlation: dict[str, Any] | None = None


class AnomalyColumnResult(BaseModel):
    """Anomaly detection result for one column."""

    column: str
    outlier_count: int
    outlier_percentage: float
    lower_bound: float
    upper_bound: float
    examples: list[dict[str, Any]] = Field(default_factory=list)


class AnomalyResult(BaseModel):
    """Anomaly detection result."""

    columns: list[AnomalyColumnResult]
    total_outliers: int


class ReportResult(BaseModel):
    """Full analysis report."""

    overview: dict[str, Any]
    quality: QualityResult
    profile: DatasetProfile
    statistics: StatisticsResult
    anomalies: AnomalyResult
    recommendations: list[str]


class AnalysisResult(BaseModel):
    """Complete analysis payload stored per dataset."""

    profile: DatasetProfile
    quality: QualityResult
    statistics: StatisticsResult
    anomalies: AnomalyResult
    report: ReportResult
