from collections.abc import AsyncGenerator
from pydoc import text
from sqlite3 import Date
import uuid

from sqlalchemy import Column, Index, SmallInteger, Text, DateTime, ForeignKey, create_engine, func, null
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import CheckConstraint, text
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker


from src.config import DATABASE_URL

class Base(DeclarativeBase):
  pass

class Jobs(Base):
  __tablename__ = "jobs"

  __table_args__ = (
    CheckConstraint(
      "status IN ('queued', 'running', 'done', 'failed')",
      name="check_job_status"
    ),
    Index("ix_jobs_status_run_after", "status", "run_after"),
    Index("ix_jobs_client_created", "client_id", "created_at")
  )

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  client_id = Column(Text, nullable=False)
  payload = Column(JSONB, nullable=False)
  status = Column(Text, nullable=False, default = "queued", server_default = text("'queued'"),)
  attempts = Column(SmallInteger, nullable=False, default=0, server_default=text("0"))
  run_after = Column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
  created_at = Column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
  updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
  last_error = Column(Text, nullable=True)

engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

sync_engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SyncSession = sessionmaker(sync_engine)

async def create_db_and_tables():
  async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
  async with async_session_maker() as session:
    yield session