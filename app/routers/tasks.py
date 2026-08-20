from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..worker import run_task
from ..auth import get_current_client

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=schemas.TaskOut, status_code=201)
def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    client: str = Depends(get_current_client),
):
    task = models.Task(
        name=task_in.name,
        payload=task_in.payload,
        max_retries=task_in.max_retries,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Hand off to Celery for async, distributed execution
    run_task.delay(str(task.id))

    return task


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: str, db: Session = Depends(get_db), client: str = Depends(get_current_client)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("", response_model=list[schemas.TaskOut])
def list_tasks(
    status: str | None = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    client: str = Depends(get_current_client),
):
    query = db.query(models.Task)
    if status:
        query = query.filter(models.Task.status == status)
    return query.order_by(models.Task.created_at.desc()).limit(limit).all()


@router.get("/{task_id}/events")
def get_task_events(task_id: str, db: Session = Depends(get_db), client: str = Depends(get_current_client)):
    events = (
        db.query(models.TaskEvent)
        .filter(models.TaskEvent.task_id == task_id)
        .order_by(models.TaskEvent.created_at.asc())
        .all()
    )
    return [
        {"status": e.status, "message": e.message, "created_at": e.created_at}
        for e in events
    ]
