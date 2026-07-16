import logging
from datetime import timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import SessionLocal
from app.executors.registry import get_executor
from app.models.task import FailedTasks, TaskStatus, Tasks
from app.utils.time import utcnow

logger = logging.getLogger(__name__)


def recover_stale_tasks(db: Session) -> None:
    cutoff = utcnow() - timedelta(seconds=settings.STALE_TASK_TIMEOUT)
    stale_tasks = (
        db.query(Tasks)
        .filter(
            Tasks.status == TaskStatus.RUNNING,
            Tasks.started_at.isnot(None),
            Tasks.started_at < cutoff,
        )
        .all()
    )
    for task in stale_tasks:
        logger.warning(
            "Recovering stale task %s (%s), running since %s",
            task.id,
            task.task_name,
            task.started_at,
        )
        task.status = TaskStatus.PENDING
        task.started_at = None
    if stale_tasks:
        db.commit()


def _retry_backoff_elapsed(task: Tasks) -> bool:
    delay = settings.RETRY_BACKOFF_BASE * (2 ** max(task.retry_count - 1, 0))
    reference = task.started_at or task.created_at
    if reference is None:
        return True
    return utcnow() >= reference + timedelta(seconds=delay)


def poll_next_task(db: Session) -> Tasks | None:
    recover_stale_tasks(db)

    pending = (
        db.query(Tasks)
        .filter(Tasks.status == TaskStatus.PENDING)
        .order_by(Tasks.created_at)
        .with_for_update(skip_locked=True)
        .first()
    )
    if pending:
        logger.debug("Claimed pending task %s (%s)", pending.id, pending.task_name)
        return pending

    retry_candidates = (
        db.query(Tasks)
        .filter(Tasks.status == TaskStatus.RETRYING)
        .order_by(Tasks.created_at)
        .limit(20)
        .all()
    )
    for candidate in retry_candidates:
        if not _retry_backoff_elapsed(candidate):
            continue
        task = (
            db.query(Tasks)
            .filter(Tasks.id == candidate.id)
            .with_for_update(skip_locked=True)
            .first()
        )
        if task:
            logger.debug(
                "Claimed retrying task %s (%s), attempt %s",
                task.id,
                task.task_name,
                task.retry_count + 1,
            )
            return task
    return None


def claim_task(db: Session, task: Tasks) -> None:
    logger.info("Claiming task %s (%s)", task.id, task.task_name)
    task.status = TaskStatus.RUNNING
    task.started_at = utcnow()
    db.commit()


def execute_task(task_id: UUID) -> None:
    with SessionLocal() as db:
        task = db.query(Tasks).filter(Tasks.id == task_id).one()
        logger.info("Executing task %s (%s)", task.id, task.task_name)
        try:
            executor = get_executor(task.task_name)
            result = executor(task.payload)
            task.status = TaskStatus.SUCCESS
            task.result = result
            task.finished_at = utcnow()
            logger.info("Task %s (%s) succeeded", task.id, task.task_name)
        except Exception as e:
            task.retry_count += 1
            if task.retry_count >= settings.MAX_RETRIES:
                task.status = TaskStatus.FAILED
                task.finished_at = utcnow()
                task.result = {"error": str(e)}
                db.add(FailedTasks(task_id=task.id, fail_reason=str(e)))
                logger.error(
                    "Task %s (%s) failed permanently after %s attempts: %s",
                    task.id,
                    task.task_name,
                    task.retry_count,
                    e,
                )
            else:
                task.status = TaskStatus.RETRYING
                logger.warning(
                    "Task %s (%s) failed (attempt %s/%s), will retry: %s",
                    task.id,
                    task.task_name,
                    task.retry_count,
                    settings.MAX_RETRIES,
                    e,
                )
        db.commit()
