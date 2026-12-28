from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from .routes import router
from .db import create_db_and_tables

@asynccontextmanager
async def lifespan(app:FastAPI):
  await create_db_and_tables()
  yield

app = FastAPI(lifespan=lifespan)

app.include_router(router, prefix="/api/v1")