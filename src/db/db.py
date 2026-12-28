from collections.abc import AsyncGenerator
from pydoc import text
from sqlite3 import Date
import uuid
import os 
from dotenv import load_dotenv

from sqlalchemy import Column, SmallInteger, String, Text, DateTime, ForeignKey, null
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import CheckConstraint
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import date, datetime

from config import DATABASE_URL

class Base(DeclarativeBase):
  pass

class Jobs(Base):
  __tablename__ = "jobs"

  __table_args__ = (
    CheckConstraint(
      "status IN ('queued, 'running', 'done', 'failed')",
      name="check_job_status"
    ),
  )

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  client_id = Column(Text, nullable=False)
  payload = Column(JSONB, nullable=False)
  status = Column(Text, nullable=False, default = "queued", server_default = text("'queued"),)
  attempts = Column(SmallInteger, nullable=False, default=0, server_default=text("0"))
  run_after = Column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
  created_at = Column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
  updated_at = Column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
  last_error = Column(Text, nullable=True)

engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
  async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
  async with async_session_maker() as session:
    yield session