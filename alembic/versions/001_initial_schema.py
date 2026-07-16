"""Initial schema and timestamptz columns.

Revision ID: 001
Revises:
Create Date: 2026-07-16

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TASK_STATUS = sa.Enum(
    "pending",
    "running",
    "success",
    "failed",
    "retrying",
    name="taskstatus",
    native_enum=False,
)


def _convert_to_timestamptz(table: str, columns: list[str]) -> None:
    for column in columns:
        op.execute(
            sa.text(
                f"""
                DO $$ BEGIN
                    IF EXISTS (
                        SELECT 1
                        FROM information_schema.columns
                        WHERE table_name = '{table}'
                          AND column_name = '{column}'
                          AND data_type = 'timestamp without time zone'
                    ) THEN
                        ALTER TABLE {table}
                        ALTER COLUMN {column} TYPE TIMESTAMPTZ
                        USING {column} AT TIME ZONE 'UTC';
                    END IF;
                END $$;
                """
            )
        )


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if "tasks" not in inspector.get_table_names():
        TASK_STATUS.create(bind, checkfirst=True)
        op.create_table(
            "tasks",
            sa.Column(
                "id",
                postgresql.UUID(as_uuid=True),
                server_default=sa.text("gen_random_uuid()"),
                nullable=False,
            ),
            sa.Column("task_name", sa.String(), nullable=False),
            sa.Column("payload", sa.JSON(), nullable=False),
            sa.Column("result", sa.JSON(), nullable=True),
            sa.Column("status", TASK_STATUS, nullable=False, server_default="pending"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_tasks_id"), "tasks", ["id"], unique=False)
        op.create_index(op.f("ix_tasks_task_name"), "tasks", ["task_name"], unique=False)

        op.create_table(
            "failed_tasks",
            sa.Column("task_id", postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column("fail_reason", sa.Text(), nullable=False),
            sa.ForeignKeyConstraint(["task_id"], ["tasks.id"]),
            sa.PrimaryKeyConstraint("task_id"),
        )
    else:
        _convert_to_timestamptz("tasks", ["created_at", "started_at", "finished_at"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if "failed_tasks" in inspector.get_table_names():
        op.drop_table("failed_tasks")

    if "tasks" in inspector.get_table_names():
        op.drop_index(op.f("ix_tasks_task_name"), table_name="tasks")
        op.drop_index(op.f("ix_tasks_id"), table_name="tasks")
        op.drop_table("tasks")

    TASK_STATUS.drop(bind, checkfirst=True)
