from enum import Enum

from pydantic import BaseModel, field_validator


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.todo


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None

    @field_validator("title", "status", mode="before")
    @classmethod
    def reject_null(cls, value):
        # Validators do not run for unset defaults, so this only fires
        # when the client explicitly sends null (columns are NOT NULL).
        if value is None:
            raise ValueError("must not be null")
        return value


class Task(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
