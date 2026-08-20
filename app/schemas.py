from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from .models import TaskStatus


class TaskCreate(BaseModel):
    name: str
    payload: Optional[str] = None
    max_retries: int = 3


class TaskOut(BaseModel):
    id: str
    name: str
    status: TaskStatus
    retries: int
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
