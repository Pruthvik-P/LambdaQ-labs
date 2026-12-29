from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from sqlalchemy import func

from src import task
from tests.helpers import add_job, change

def submit(client, client_id="a"):
  return client.post("/api/v1/jobs", json={"client_id": client_id, "payload": {}})

def test_eleventh_job_is_rejected(client):
  assert [submit(client).status_code for _ in range(10)] == [202] * 10
  response = submit(client)
  assert response.status_code == 429
  assert int(response.headers["Retry-After"]) >= 1
  assert submit(client, "b").status_code == 202

def test_limit_resets_after_minute(client):
  for _ in range(10):
    submit(client)
  change(created_at = func.now() - timedelta(seconds=61))
  assert submit(client).status_code == 202

def test_parallel_submissions_respect_limit(client):
  with ThreadPoolExecutor(10) as pool:
    codes = list(pool.map(lambda _: submit(client).status_code, range(20)))

  assert codes.count(202) == 10
  assert codes.count(429) == 10

def test_only_two_jobs_run_per_client():
  jobs= [add_job("a") for _ in range(8)]
  with ThreadPoolExecutor(8) as pool:
    results = list(pool.map(task.claim, jobs))

  assert sum(r is not None for r in results) == 2
  assert task.claim(add_job("b")) == 1