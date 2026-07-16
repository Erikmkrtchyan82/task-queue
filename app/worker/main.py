import logging
import signal
from time import sleep

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import SessionLocal
from app.executors.registry import list_executors
from app.worker.runner import poll_next_task, run_task

logger = logging.getLogger(__name__)

_running = True


def _shutdown(signum, frame):
    global _running
    _running = False
    logger.info("Shutdown signal received: %s", signum)


def main():
    setup_logging()
    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    import app.executors  # noqa: F401 — load executor modules

    logger.info(
        "Worker started (poll_interval=%ss, max_retries=%s, executors=%s)",
        settings.POLL_INTERVAL,
        settings.MAX_RETRIES,
        list_executors(),
    )

    while _running:
        with SessionLocal() as db:
            task = poll_next_task(db)
            if task:
                run_task(db, task)

        sleep(settings.POLL_INTERVAL)

    logger.info("Worker stopped")


if __name__ == "__main__":
    main()
