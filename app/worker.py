"""
Celery worker: executes background jobs and updates task state + audit trail
in Postgres. This is where 'distributed execution' actually happens -
run multiple worker processes/containers pointed at the same Redis broker
to scale horizontally.
"""
import time
import random

from .celery_app import celery_app
from .database import SessionLocal
from .models import Task, TaskEvent, TaskStatus


def _log_event(db, task_id, status, message=None):
    db.add(TaskEvent(task_id=task_id, status=status, message=message))
    db.commit()


@celery_app.task(bind=True)
def run_task(self, task_id: str):
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        task.status = TaskStatus.RUNNING
        db.commit()
        _log_event(db, task.id, TaskStatus.RUNNING, "Worker picked up task")

        try:
            # Simulated unit of work. Replace with real job logic.
            time.sleep(random.uniform(0.5, 2.0))
            if random.random() < 0.15:
                raise RuntimeError("Simulated transient failure")

            task.status = TaskStatus.SUCCESS
            task.result = f"Task '{task.name}' completed successfully"
            db.commit()
            _log_event(db, task.id, TaskStatus.SUCCESS, task.result)

        except Exception as exc:
            task.retries += 1
            if task.retries <= task.max_retries:
                task.status = TaskStatus.RETRYING
                db.commit()
                _log_event(db, task.id, TaskStatus.RETRYING, str(exc))
                raise self.retry(exc=exc, countdown=2 ** task.retries)
            else:
                task.status = TaskStatus.FAILED
                task.error = str(exc)
                db.commit()
                _log_event(db, task.id, TaskStatus.FAILED, str(exc))
    finally:
        db.close()
