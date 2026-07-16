from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.task import TaskStatus
from app.schemas.task import TaskCreate, TaskFailureResponse, TaskResponse, TaskResult
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    return task_service.create_task(db, task)


@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    status: TaskStatus | None = None,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
):
    return task_service.list_tasks(db, status=status, limit=limit)


@router.get("/{task_id}/result", response_model=TaskResult)
async def get_task(task_id: UUID, db: Session = Depends(get_db)):
    return task_service.get_task(db, task_id)


@router.get("/{task_id}/failure", response_model=TaskFailureResponse)
async def get_task_failure(task_id: UUID, db: Session = Depends(get_db)):
    return task_service.get_task_failure(db, task_id)
