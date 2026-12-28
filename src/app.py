from fastapi import FastAPI, HTTPException
from api.api import router
from contextlib import asynccontextmanager

from db.db import create_db_and_tables

@asynccontextmanager
async def lifespan(app:FastAPI):
  await create_db_and_tables()
  yield

app = FastAPI(lifespan=lifespan)

app.include_router(router, prefix="/api/v1")