"""Analysis pipeline orchestration."""

import json
from pathlib import Path
from typing import Any

import pandas as pd

from app.config import ANALYSIS_DIR, UPLOAD_DIR
from app.services.anomaly import AnomalyDetector
from app.services.profiler import DatasetProfiler
from app.services.quality import DataQualityService
from app.services.report import ReportGenerator
from app.services.statistics import StatisticsService


def ensure_data_dirs() -> None:
    """Create data directories if they do not exist."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)


def run_analysis(df: pd.DataFrame, filename: str) -> dict[str, Any]:
    """Run full analysis pipeline on a DataFrame."""
    profile = DatasetProfiler.profile(df)
    quality = DataQualityService.analyze(df)
    statistics = StatisticsService.analyze(df)
    anomalies = AnomalyDetector.detect(df)
    report = ReportGenerator.generate(profile, quality, statistics, anomalies, filename)

    return {
        "profile": profile,
        "quality": quality,
        "statistics": statistics,
        "anomalies": anomalies,
        "report": report,
    }


def save_analysis(dataset_id: int, analysis: dict[str, Any]) -> Path:
    """Persist analysis results to JSON."""
    ensure_data_dirs()
    path = ANALYSIS_DIR / f"{dataset_id}.json"
    path.write_text(json.dumps(analysis, default=str), encoding="utf-8")
    return path


def load_analysis(dataset_id: int) -> dict[str, Any] | None:
    """Load persisted analysis results."""
    path = ANALYSIS_DIR / f"{dataset_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_upload(dataset_id: int, filename: str, content: bytes) -> Path:
    """Save uploaded CSV to disk."""
    ensure_data_dirs()
    path = UPLOAD_DIR / f"{dataset_id}_{filename}"
    path.write_bytes(content)
    return path


def get_upload_path(dataset_id: int, filename: str) -> Path:
    """Return expected upload path for a dataset."""
    return UPLOAD_DIR / f"{dataset_id}_{filename}"
