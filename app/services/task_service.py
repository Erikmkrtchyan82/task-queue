import logging
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.executors.registry import list_executors
from app.models.task import FailedTasks, TaskStatus, Tasks
from app.schemas.task import TaskCreate

logger = logging.getLogger(__name__)


def create_task(db: Session, task: TaskCreate) -> Tasks:
    available = list_executors()
    if task.task_name not in available:
        logger.warning("Rejected unknown task_name '%s'", task.task_name)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown task_name '{task.task_name}'. Available: {available}",
        )

    new_task = Tasks(task_name=task.task_name, payload=task.payload)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    logger.info("Created task %s (%s)", new_task.id, new_task.task_name)
    return new_task


def get_task(db: Session, task_id: UUID) -> Tasks:
    task = db.query(Tasks).filter(Tasks.id == task_id).first()
    if not task:
        logger.debug("Task %s not found", task_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with {task_id} id does not exist",
        )
    return task


def list_tasks(
    db: Session,
    status: TaskStatus | None = None,
    limit: int = 50,
) -> list[Tasks]:
    query = db.query(Tasks).order_by(Tasks.created_at.desc())
    if status is not None:
        query = query.filter(Tasks.status == status)
    tasks = query.limit(limit).all()
    logger.debug("Listed %s tasks (status=%s, limit=%s)", len(tasks), status, limit)
    return tasks


def get_task_failure(db: Session, task_id: UUID) -> FailedTasks:
    failure = db.query(FailedTasks).filter(FailedTasks.task_id == task_id).first()
    if not failure:
        logger.debug("No failure record for task %s", task_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No failure record for task {task_id}",
        )
    return failure
