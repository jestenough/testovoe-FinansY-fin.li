import json
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.router import router
from core.config import settings
from core.migrations import upgrade_head

@asynccontextmanager
async def root_lifespan(app: FastAPI):
    if settings.AUTO_MIGRATE:
        await upgrade_head(str(settings.alembic_database_uri))
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    docs_url="/docs",
    redoc_url=None,
    lifespan=root_lifespan
)
app.include_router(router)
