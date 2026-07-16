# Task Queue

A lightweight async task queue built with FastAPI, PostgreSQL, and a polling worker.

## Architecture

```text
Client → API (FastAPI) → PostgreSQL ← Worker (poll loop) → Executors
```

- **API** — submit tasks, poll status/results
- **PostgreSQL** — persistence and queue (DB polling, no Redis)
- **Worker** — claims `pending` / `retrying` tasks and runs them in a thread pool
- **Executors** — pluggable handlers registered by `task_name`

### Concurrency

Each worker process runs I/O-bound executors (e.g. email, HTTP) in a `ThreadPoolExecutor` sized by `WORKER_CONCURRENCY` (default 10). The poll loop claims tasks on the main thread; each thread gets its own DB session when writing results.

Run multiple worker containers for horizontal scaling — task claiming uses `FOR UPDATE SKIP LOCKED`:

```bash
docker compose up --scale worker=3
```

### Task lifecycle

`pending` → `running` → `success`

On failure: `running` → `retrying` → (retry) or `failed` (after max retries)

## Quick start

1. Create a `.env` file in the project root (see [Configuration](#configuration)).
2. Start the stack:

```bash
docker compose up --build
```

Services:

| Service | URL / role |
|---------|------------|
| API | http://localhost:8000 |
| Docs | http://localhost:8000/docs |
| Worker | starts after API, polls for tasks |
| Postgres | port 5432 |

### Useful commands

```bash
# Rebuild after dependency changes (pyproject.toml)
docker compose build

# Restart worker after code changes (API auto-reloads)
docker compose restart worker

# Follow logs
docker compose logs -f app worker

# Reset database (wipes all tasks)
docker compose down -v
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check (includes DB connectivity) |
| POST | `/tasks/` | Submit a task |
| GET | `/tasks/` | List tasks (`?status=pending&limit=50`) |
| GET | `/tasks/{id}/result` | Get task result |
| GET | `/tasks/{id}/failure` | Get failure details (permanently failed tasks) |

### Submit a task

Built-in executor: `send_email`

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

Create `.env` in the project root:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=pswd
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=tasks

POLL_INTERVAL=3
MAX_RETRIES=3
STALE_TASK_TIMEOUT=300
RETRY_BACKOFF_BASE=5
WORKER_CONCURRENCY=10
LOG_LEVEL=INFO
```

Docker Compose overrides `POSTGRES_HOST` to `postgres` for app and worker containers.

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
| `WORKER_CONCURRENCY` | `10` | Max concurrent tasks per worker process (thread pool) |
| `LOG_LEVEL` | `INFO` | Log verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

## Adding a new executor

1. Create a package under `app/executors/jobs/`:

```text
app/executors/jobs/my_job/
├── __init__.py
└── my_job.py
```

2. Register with the decorator:

```python
# app/executors/jobs/my_job/my_job.py
from app.executors.registry import executor

@executor
def my_job(payload: dict) -> dict:
    return {"done": True}
```

3. Restart the worker — executors are auto-discovered from `app/executors/jobs/`

The `task_name` in API requests must match the registered name (function name by default, or `@executor("custom_name")`).

## Local development (without Docker)

```bash
uv sync
docker compose up postgres -d
uvicorn app.main:app --reload        # runs migrations on startup
python -m app.worker.main            # in a second terminal
```

## Database migrations

Schema changes are managed with [Alembic](https://alembic.sqlalchemy.org/). Migrations run automatically when the **API** starts. The worker waits for the API container before starting.

```bash
# Apply migrations manually
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "describe change"
```

After changing `app/models/`, run `alembic upgrade head` (or restart the API) before the worker processes tasks.

## Project layout

```text
app/
├── main.py              # FastAPI app
├── routers/             # HTTP endpoints
├── services/            # Business logic
├── models/              # SQLAlchemy models
├── schemas/             # Pydantic request/response models
├── executors/           # Job registry + job modules
├── worker/              # Polling worker
└── db/                  # Engine, sessions, migration runner
alembic/                 # Migration scripts
docker-compose.yml       # app + worker + postgres
Dockerfile               # Shared image for app and worker
```
