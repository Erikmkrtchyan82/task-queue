from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    task_name: str
    payload: dict


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: TaskStatus
    created_at: datetime


class TaskResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: TaskStatus
    result: dict | None = None
    created_at: datetime
    finished_at: datetime | None = None


class TaskFailureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    task_id: UUID
    fail_reason: str
