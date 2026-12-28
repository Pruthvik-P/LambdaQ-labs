import random
import time
import uuid
from datetime import timedelta

from sqlalchemy import func, select

from src.celery_app import celery
from src.db import Jobs, SyncSession

MAX_RUNNING = 2
MAX_ATTEMPTS = 4
STALE_AFTER = timedelta(seconds=30)

def claim(job_id: uuid.UUID) -> int | None:
  with SyncSession.begin() as session:
    job = session.get(Jobs, job_id)
    if job is None:
      return None

    session.execute(
      select(func.pg_advisory_xact_lock(func.hashtext(job.client_id)))
    )
    session.refresh(job)

    now = session.scalar(select(func.now()))
    if job.status != "queued" or job.run_after > now:
      return None

    running = session.scalar(
      select(func.count()).select_from(Jobs).where(
        Jobs.client_id == job.client_id, Jobs.status == "running"
      )
    )

    if running >= MAX_RUNNING:
      return None
    job.status = "running"
    job.attempts +=1
    return job.attempts

def execute(rnd=random, sleep=time.sleep):
  sleep(rnd.uniform(1, 5))
  if rnd.random() < 0.2:
    raise RuntimeError("Simulated failure")

def finish(job_id: uuid.UUID, attempt:int, error:str | None) -> int | None:
  with SyncSession.begin() as session:
    job = session.get(Jobs, job_id, with_for_update=True)

    if job is None or job.status != "running" or job.attempts != attempt:
      return None

    job.last_error = error
    if error is None:
      job.status = "done"
    elif attempt >= MAX_ATTEMPTS:
      job.status = "failed"
    else:
      delay = 2 ** (attempt - 1)
      job.status = "queued"
      job.run_after = func.now() + timedelta(seconds=delay)
      return delay
  return None

@celery.task(name="run_job")
def run_job(job_id:str) -> None:
  uid = uuid.UUID(job_id)
  attempt = claim(uid)
  if attempt is None:
    return
  
  try:
    execute()
    error = None
  
  except Exception as exc:
    error = str(exc)

  delay = finish(uid, attempt, error)
  if delay is not None:
    run_job.apply_async(args=[job_id], countdown=delay)

@celery.task(name="sweep")
def sweep():
  with SyncSession.begin() as session:
    stale = session.scalars(
      select(Jobs)
      .where(Jobs.status == "running", Jobs.updated_at < func.now() - STALE_AFTER)
      .with_for_update(skip_locked=True)
    )
    for job in stale:
      job.status = "failed" if job.attempts >= MAX_ATTEMPTS else "queued"
      job.last_error = "worker stopped during the job"

  with SyncSession() as session:
    due = session.scalars(
      select(Jobs.id)
      .where(Jobs.status == "queued", Jobs.run_after <= func.now())
      .order_by(Jobs.created_at)
    ).all()

  for job_id in due:
    run_job.delay(str(job_id))