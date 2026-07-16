from time import sleep

from app.db.database import SessionLocal
from app.worker.runner import poll_next_task, run_task
from app.worker.config import settings


def main():
    print("Worker startup")
    import app.executors

    while True:
        with SessionLocal() as db:
            task = poll_next_task(db)
            if task:
                run_task(db, task)

        sleep(settings.POLL_INTERVAL)


if __name__ == "__main__":
    main()
