"""Application configuration."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
ANALYSIS_DIR = DATA_DIR / "analysis"

MAX_UPLOAD_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB
ALLOWED_EXTENSIONS = {".csv"}
MIN_ROWS = 1
MAX_NUMERIC_COLUMNS_FOR_CORRELATION = 20
ANOMALY_EXAMPLE_LIMIT = 5
PREVIEW_ROW_LIMIT = 50

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://datapulse:datapulse@localhost:5432/datapulse",
)
