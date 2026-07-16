from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import tasks
from app.db.database import init_db

def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_db()
        yield

    app = FastAPI(title="Task Queue", lifespan=lifespan)
    app.include_router(tasks.router)
    return app

app = create_app()
