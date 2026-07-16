from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.task import TaskCreate, TaskResponse, TaskResult
from app.services import task_service

router = APIRouter(prefix='/tasks', tags=['tasks'])


@router.post("/", response_model=TaskResponse)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    return task_service.create_task(db, task)


@router.get("/{task_id}/result", response_model=TaskResult)
async def get_task(task_id: UUID, db: Session = Depends(get_db)):
    return task_service.get_task(db, task_id)
