"""Pytest fixtures for DataPulse tests."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Use in-memory SQLite for tests before importing app modules.
os.environ["DATABASE_URL"] = "sqlite://"

from app.database import Base, get_db
from app.main import app
from app.services.pipeline import ensure_data_dirs

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


@pytest.fixture(autouse=True)
def setup_database(tmp_path, monkeypatch):
    """Create fresh database and data dirs for each test."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    data_dir = tmp_path / "data"
    upload_dir = data_dir / "uploads"
    analysis_dir = data_dir / "analysis"
    upload_dir.mkdir(parents=True)
    analysis_dir.mkdir(parents=True)

    monkeypatch.setattr("app.config.DATA_DIR", data_dir)
    monkeypatch.setattr("app.config.UPLOAD_DIR", upload_dir)
    monkeypatch.setattr("app.config.ANALYSIS_DIR", analysis_dir)
    monkeypatch.setattr("app.services.pipeline.UPLOAD_DIR", upload_dir)
    monkeypatch.setattr("app.services.pipeline.ANALYSIS_DIR", analysis_dir)

    yield

    Base.metadata.drop_all(bind=TEST_ENGINE)


def _override_get_db() -> Generator[Session, None, None]:
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client() -> TestClient:
    """FastAPI test client with overridden database."""
    app.dependency_overrides[get_db] = _override_get_db
    ensure_data_dirs()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
