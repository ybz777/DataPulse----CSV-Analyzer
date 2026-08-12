"""CSV ingestion service."""

import re
from pathlib import Path

import pandas as pd

from app.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES, MIN_ROWS

ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")


class IngestionError(Exception):
    """Raised when CSV ingestion fails."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def sanitize_filename(filename: str) -> str:
    """Return a safe filename without path components."""
    name = Path(filename).name
    name = re.sub(r"[^\w.\-]", "_", name)
    return name or "upload.csv"


def validate_upload(filename: str, content: bytes) -> None:
    """Validate uploaded file metadata and size."""
    if not filename:
        raise IngestionError("No filename provided.")

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise IngestionError(
            f"Unsupported file type '{ext}'. Only CSV files are accepted."
        )

    if not content:
        raise IngestionError("Uploaded file is empty.")

    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise IngestionError(
            f"File exceeds maximum size of {MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB."
        )


def load_csv(content: bytes) -> pd.DataFrame:
    """Load CSV bytes into a DataFrame with encoding fallbacks."""
    validate_upload("upload.csv", content)

    last_error: Exception | None = None
    for encoding in ENCODINGS:
        try:
            from io import BytesIO

            df = pd.read_csv(BytesIO(content), encoding=encoding)
            break
        except UnicodeDecodeError as exc:
            last_error = exc
            continue
        except pd.errors.EmptyDataError:
            raise IngestionError("CSV file contains no data.") from None
        except pd.errors.ParserError as exc:
            raise IngestionError(f"Malformed CSV file: {exc}") from exc
    else:
        raise IngestionError(
            f"Unable to decode CSV file: {last_error}"
        ) from last_error

    if df.empty:
        raise IngestionError("CSV file contains no rows.")

    if len(df.columns) == 0:
        raise IngestionError("CSV file contains no columns.")

    if len(df) < MIN_ROWS:
        raise IngestionError("CSV file must contain at least one data row.")

    # Handle duplicate column names by making them unique.
    if df.columns.duplicated().any():
        cols = pd.Series(df.columns)
        for dup in cols[cols.duplicated()].unique():
            indices = [i for i, c in enumerate(cols) if c == dup]
            for idx, pos in enumerate(indices):
                if idx > 0:
                    cols.iloc[pos] = f"{dup}_{idx}"
        df.columns = cols

    return df


def load_csv_from_path(path: Path) -> pd.DataFrame:
    """Load a CSV from disk."""
    content = path.read_bytes()
    return load_csv(content)
