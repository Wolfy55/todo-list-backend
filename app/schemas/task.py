"""Contrato JSON de tarefa."""

from datetime import date

from pydantic import Field

from app.models.enums import TaskPriority, TaskStatus
from app.schemas.base import InputSchema, OutputSchema, UTCDateTime


# ----------------------------------------------------------------- Tarefa

class TaskCreate(InputSchema):
    """Dados recebidos na criação de uma tarefa.

    Não há `userId`: o dono é sempre quem está autenticado. O status
    também não é aceito: toda tarefa nasce pendente (RN-02).
    """

    title: str = Field(min_length=1, max_length=200)
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: date | None = None

class TaskUpdate(InputSchema):
    """Campos que podem ser alterados. Todos opcionais (atualização parcial)."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    priority: TaskPriority | None = None
    deadline: date | None = None
    status: TaskStatus | None = None

class TaskOut(OutputSchema):
    """Representação completa de uma tarefa nas respostas da API."""

    id: int
    user_id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    deadline: date | None
    created_at: UTCDateTime
    updated_at: UTCDateTime
    completed_at: UTCDateTime | None