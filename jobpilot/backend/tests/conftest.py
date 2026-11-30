import os
import sys
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
TMP = tempfile.mkdtemp(prefix="jobpilot-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{TMP}/test.db"
os.environ["JOBPILOT_DEMO_MODE"] = "true"
os.environ["JOBPILOT_ADMIN_PASSWORD"] = ""
os.environ["JOBPILOT_SESSION_SECRET"] = "test-secret"
os.environ["OPENROUTER_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["JOBPILOT_DISABLE_SCHEDULER"] = "true"

import pytest
from fastapi.testclient import TestClient

from app.db import init_db
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    init_db()
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client