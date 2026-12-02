from datetime import date
from pydantic import Field, model_validator
from app.models.enums import TaskPriority, TaskStatus
from app.schemas.base import InputSchema, OutputSchema, UTCDateTime

class TaskCreate(InputSchema):
    title: str = Field(min_length=1, max_length=200)
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: date | None = None

class TaskUpdate(InputSchema):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    priority: TaskPriority | None = None
    deadline: date | None = None
    status: TaskStatus | None = None
    @model_validator(mode="after")
    def at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo para atualizar.")
        return self

class TaskOut(OutputSchema):
    id: int
    user_id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    deadline: date | None
    created_at: UTCDateTime
    updated_at: UTCDateTime
    completed_at: UTCDateTime | None

class SummaryOut(OutputSchema):
    total: int
    pending: int
    completed: int
