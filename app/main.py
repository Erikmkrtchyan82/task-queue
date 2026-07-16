import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.logging import setup_logging
from app.db.database import init_db
from app.executors.registry import list_executors
from app.routers import health, tasks

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        setup_logging()
        import app.executors  # noqa: F401 — register job handlers for validation

        init_db()
        logger.info("API started with executors: %s", list_executors())
        yield
        logger.info("API shutting down")

    app = FastAPI(title="Task Queue", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(tasks.router)
    return app


app = create_app()
