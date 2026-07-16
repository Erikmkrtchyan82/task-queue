from datetime import datetime

from sqlalchemy.orm import Session

from app.executors.registery import get_executor
from app.models.task import FailedTasks, TaskStatus, Tasks
from app.worker.config import settings


def poll_next_task(db: Session) -> Tasks | None:
    return (
        db.query(Tasks)
        .filter(Tasks.status.in_((TaskStatus.PENDING, TaskStatus.RETRYING)))
        .order_by(Tasks.created_at)
        .with_for_update(skip_locked=True)
        .first()
    )


def run_task(db: Session, task: Tasks) -> None:
    task.status = TaskStatus.RUNNING
    task.started_at = datetime.now()
    db.commit()

    try:
        executor = get_executor(task.task_name)
        result = executor(task.payload)
        task.status = TaskStatus.SUCCESS
        task.result = result
        task.finished_at = datetime.now()
    except Exception as e:
        task.retry_count += 1
        if task.retry_count >= settings.MAX_RETRIES:
            task.status = TaskStatus.FAILED
            task.finished_at = datetime.now()
            task.result = {"error": str(e)}
            db.add(FailedTasks(task_id=task.id, fail_reason=str(e)))
        else:
            task.status = TaskStatus.RETRYING
    db.commit()
