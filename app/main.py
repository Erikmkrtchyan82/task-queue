from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import init_db
from app.routers import health, tasks


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        import app.executors  # noqa: F401 — register job handlers for validation

        init_db()
        yield

    app = FastAPI(title="Task Queue", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(tasks.router)
    return app


app = create_app()
