from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.contollers import job_controller
from src.db import get_async_session
from src.schemas import JobRequest

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("", status_code=202)
async def create(body: JobRequest, session:AsyncSession = Depends(get_async_session)):
  return await job_controller.create_job(session, body)

@router.get("/{job_id}")
async def read(job_id: UUID, session:AsyncSession = Depends(get_async_session)):
  return await job_controller.get_job(session, job_id)