from datetime import timedelta

from sqlalchemy import func

from src import task
from tests.helpers import add_job, change, load

def fail():
  raise RuntimeError("FAILED")


def test_failing_four_times(monkeypatch, published):
  monkeypatch.setattr(task, "execute", fail)
  job_id = add_job()

  for _ in range(4):
    task.run_job(str(job_id))
    change(run_after=func.now())

  job = load(job_id)
  assert (job.status, job.attempts) == ("failed", 4)
  assert published == [1, 2, 4]

def test_retry_waits_for_delay(monkeypatch):
  monkeypatch.setattr(task, "execute", fail)
  job_id = add_job()
  task.run_job(str(job_id))
  assert task.claim(job_id) is None

def test_retry_can_succeed(monkeypatch):
  job_id = add_job()
  monkeypatch.setattr(task, "execute", fail)
  task.run_job(str(job_id))

  change(run_after=func.now())
  monkeypatch.setattr(task, "execute", lambda: None)
  task.run_job(str(job_id))

  job = load(job_id)
  assert (job.status, job.attempts) == ("done", 2)

def tesst_sweep_requeues_stale_job():
  job_id = add_job()
  task.claim(job_id)
  change(updated_at=func.now() - timedelta(minutes=1))
  task.sweep()
  assert load(job_id).status == "queued"