import asyncio
import os

os.environ["DATABASE_URL"] = "postgresql+psycopg://jobs:jobs@localhost:5432/jobs_test"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from src import task
from src.app import app
from src.db import sync_engine

@pytest.fixture(scope="session")
def client():
  options = {"loop_factory": asyncio.SelectorEventLoop}
  with TestClient(app, backend_options=options) as c:
    yield c


@pytest.fixture(autouse=True)
def clean_db(client):
  with sync_engine.begin() as conn:
    conn.execute(text("TRUNCATE jobs"))


@pytest.fixture(autouse=True)
def published(monkeypatch):
  delays = []
  monkeypatch.setattr(task.run_job, "delay", lambda *a, **k: None)
  monkeypatch.setattr(
    task.run_job, "apply_async", lambda *a, **k: delays.append(k["countdown"])
  )
  return delays