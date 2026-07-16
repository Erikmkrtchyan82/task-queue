# Task Queue

A lightweight async task queue built with FastAPI, PostgreSQL, and a polling worker.

## Architecture

- **API** accepts tasks and exposes status/results
- **PostgreSQL** stores the queue and outcomes
- **Worker** polls for `pending` / `retrying` tasks and dispatches them
- **Executors** are pluggable handlers registered by `task_name`

## Quick start

```bash
docker compose up --build
```

Rebuild images after dependency changes:

```bash
docker compose build
```

Restart the worker after code changes (the API auto-reloads):

```bash
docker compose restart worker
```

Services:

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Worker: runs automatically in Docker Compose

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/tasks/` | Submit a task |
| GET | `/tasks/` | List tasks (`?status=pending&limit=50`) |
| GET | `/tasks/{id}/result` | Get task result |
| GET | `/tasks/{id}/failure` | Get failure details |

### Submit a task

```bash
curl -X POST http://localhost:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"task_name": "send_email", "payload": {"to": "a@b.com", "subject": "Hi"}}'
```

### Poll result

```bash
curl http://localhost:8000/tasks/<task-id>/result
```

## Configuration

Copy `.env` and adjust as needed:

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `postgres` | Database user |
| `POSTGRES_PASSWORD` | | Database password |
| `POSTGRES_HOST` | `localhost` | Database host (`postgres` in Docker) |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `tasks` | Database name |
| `POLL_INTERVAL` | `3` | Worker poll interval (seconds) |
| `MAX_RETRIES` | `3` | Max attempts before permanent failure |
| `STALE_TASK_TIMEOUT` | `300` | Reset stuck `running` tasks after N seconds |
| `RETRY_BACKOFF_BASE` | `5` | Base retry delay; grows exponentially |
| `LOG_LEVEL` | `INFO` | Log verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

## Adding a new executor

1. Create a module under `app/executors/jobs/`, e.g. `app/executors/jobs/my_job/run.py`
2. Register with the decorator:

```python
from app.executors.registry import executor

@executor
def my_job(payload: dict) -> dict:
    return {"done": True}
```

3. Restart the worker — executors are auto-discovered from `app/executors/jobs/`

## Local development (without Docker)

```bash
uv sync
docker compose up postgres -d
alembic upgrade head
uvicorn app.main:app --reload
python -m app.worker.main
```

## Database migrations

Schema changes are managed with Alembic. Migrations run automatically on API and worker startup.

```bash
# Apply migrations manually
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "describe change"
```
