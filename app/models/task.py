import enum

from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, JSON, String, Text, text
from sqlalchemy.dialects.postgresql import UUID

from app.db.database import Base
from app.utils.time import utcnow


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class Tasks(Base):
    __tablename__ = "tasks"
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"), index=True)
    task_name = Column(String, index=True, nullable=False)
    payload = Column(JSON, nullable=False)
    result = Column(JSON, nullable=True)
    status = Column(SQLEnum(TaskStatus, native_enum=False), default=TaskStatus.PENDING, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)


class FailedTasks(Base):
    __tablename__ = "failed_tasks"
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), primary_key=True)
    fail_reason = Column(Text, nullable=False)
