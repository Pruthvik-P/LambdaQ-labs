import uuid

from sqlalchemy import update

from src.db import Jobs, SyncSession

def add_job(client_id="a"):
  job_id = uuid.uuid4()
  with SyncSession.begin() as s:
    s.add(Jobs(id=job_id, client_id = client_id, payload={}))
  return job_id


def load(job_id):
  with SyncSession() as s:
    return s.get(Jobs, job_id)

def change(**values):
  with SyncSession.begin() as s:
    s.execute(update(Jobs).values(**values))