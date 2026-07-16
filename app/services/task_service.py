from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Tasks
from app.schemas.task import TaskCreate

def create_task(db: Session, task: TaskCreate) -> Tasks:
    new_task = Tasks(**task.model_dump())
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


def get_task(db: Session, task_id: UUID) -> Tasks:
    task = db.query(Tasks).filter(Tasks.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with {task_id} id does not exist",
        )
    return task
