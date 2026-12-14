"""Pytest fixtures for CareerConnect AI backend tests using isolated SQLite test DB."""

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

# Ensure test runs never depend on developer .env secrets
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("ADZUNA_APP_ID", "")
os.environ.setdefault("ADZUNA_APP_KEY", "")

from app.core.config import get_settings  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services.company_service import seed_companies_if_empty  # noqa: E402


@pytest.fixture()
def test_client(tmp_path):
    """Provide an isolated FastAPI TestClient backed by a fresh temporary SQLite DB and upload dir."""
    db_file = tmp_path / "test_careerconnect.db"
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Override upload dir & clear settings cache cleanly
    os.environ["UPLOAD_DIR"] = str(upload_dir)
    os.environ["GEMINI_API_KEY"] = ""
    os.environ["ADZUNA_APP_ID"] = ""
    os.environ["ADZUNA_APP_KEY"] = ""
    get_settings.cache_clear()

    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db_seed = TestingSessionLocal()
    try:
        seed_companies_if_empty(db_seed)
    finally:
        db_seed.close()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, TestingSessionLocal
    app.dependency_overrides.clear()
    get_settings.cache_clear()
