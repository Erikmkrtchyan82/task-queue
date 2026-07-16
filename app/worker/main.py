import logging
import signal
from time import sleep
from concurrent.futures import Future, ThreadPoolExecutor

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import SessionLocal
from app.executors.registry import list_executors
from app.worker.runner import poll_next_task, claim_task, execute_task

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
        "Worker started (poll_interval=%ss, max_retries=%s, concurrency=%s, executors=%s)",
        settings.POLL_INTERVAL,
        settings.MAX_RETRIES,
        settings.WORKER_CONCURRENCY,
        list_executors(),
    )

    pool = ThreadPoolExecutor(max_workers=settings.WORKER_CONCURRENCY)
    active_futures: set[Future] = set()

    while _running:
        for future in list(active_futures):
            if future.done() and (exc := future.exception()):
                logger.error("Task thread failed: %s", exc, exc_info=exc)
        active_futures = {f for f in active_futures if not f.done()}

        slots = settings.WORKER_CONCURRENCY - len(active_futures)
        if slots > 0:
            with SessionLocal() as db:
                for _ in range(slots):
                    task = poll_next_task(db)
                    if not task:
                        break
                    claim_task(db, task)
                    future = pool.submit(
                        execute_task,
                        task.id
                    )
                    active_futures.add(future)

        sleep(settings.POLL_INTERVAL)

    if active_futures:
        logger.info("Waiting for %s in-flight tasks to finish", len(active_futures))
    pool.shutdown(wait=True)
    logger.info("Worker stopped")


if __name__ == "__main__":
    main()
