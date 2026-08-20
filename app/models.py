import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Enum, Integer, Text

from .database import Base


def _uuid_str() -> str:
    return str(uuid.uuid4())


class TaskStatus(str, enum.Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


class Task(Base):
    __tablename__ = "tasks"

    # Stored as a string UUID rather than a Postgres-native UUID column so the
    # same models work against Postgres in prod and SQLite in tests.
    id = Column(String(36), primary_key=True, default=_uuid_str)
    name = Column(String, nullable=False)
    payload = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    retries = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class TaskEvent(Base):
    """Audit trail: every state transition of a task is logged here."""
    __tablename__ = "task_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(36), nullable=False)
    status = Column(String, nullable=False)
    message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
