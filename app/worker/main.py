import signal
from time import sleep

from app.core.config import settings
from app.db.database import SessionLocal
from app.worker.runner import poll_next_task, run_task

_running = True


def _shutdown(signum, frame):
    global _running
    _running = False
    print(f"Worker shutting down (signal {signum})")


def main():
    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    print("Worker startup")
    import app.executors  # noqa: F401 — load executor modules

    while _running:
        with SessionLocal() as db:
            task = poll_next_task(db)
            if task:
                run_task(db, task)

        sleep(settings.POLL_INTERVAL)

    print("Worker stopped")


if __name__ == "__main__":
    main()
