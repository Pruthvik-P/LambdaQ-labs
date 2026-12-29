import logging
import math
import uuid
from datetime import timedelta

from fastapi import HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import Jobs
from src.schemas import JobRequest
from src.task import run_job

LIMIT = 10
WINDOW =timedelta(seconds=60)
logger = logging.getLogger(__name__)

async def check_rate_limit(session:AsyncSession, client_id:str):
  await session.execute(select(func.pg_advisory_xact_lock(func.hashtext(client_id))))
  result = await session.execute(
    select(func.count(), func.min(Jobs.created_at), func.now()).where(
      Jobs.client_id == client_id,
      Jobs.created_at > func.now() -WINDOW
    )
  )
  count, oldest, now = result.one()

  if count >= LIMIT:
    retry_after = max(1, math.ceil((oldest + WINDOW- now).total_seconds()))
    raise HTTPException(
      429,
      f"Rate limit: {LIMIT} jobs per minute. Return in {retry_after}s",
      headers={"retry-after": str(retry_after)}
    )

async def create_job(session:AsyncSession, body:JobRequest) ->dict:
  async with session.begin():
    await check_rate_limit(session, body.client_id)
    job = Jobs(id=uuid.uuid4(), client_id=body.client_id, payload=body.payload)
    session.add(job)

    try:
      await run_in_threadpool(run_job.delay, str(job.id))
    except Exception:
      logger.exception("Publish failed: the sweep will pick up job ", job.id)

    return {"id": job.id}

async def get_job(session:AsyncSession, job_id:uuid.UUID):
  job= await session.get(Jobs, job_id)
  if job is None:
    raise HTTPException(404, "Job not found")

  return {
    "id": job.id,
    "status": job.status,
    "attempts": job.attempts
    }