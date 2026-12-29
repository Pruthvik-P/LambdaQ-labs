from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

class JobRequest(BaseModel):
  client_id: str = Field(min_length=1, max_length=100)
  payload: dict[str, Any]

class JobCreated(BaseModel):
  id: UUID

class JobStatus(BaseModel):
  id: UUID
  status: Literal["queued", "running", "done", "failed"]
  attempts: int