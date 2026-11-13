"""Acesso aos dados de tarefa: filtros e busca."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from app.models import Task
from app.models.enums import TaskPriority, TaskStatus
from app.repositories.base import BaseRepository

@dataclass(frozen=True)
class TaskFilters:
    """Critérios de uma consulta de tarefas."""

    user_id: int
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    deadline_at: date | None = None
    search: str | None = None

class TaskRepository(BaseRepository[Task]):
    """Acesso aos dados de tarefa."""

    @property
    def model(self) -> type[Task]:
        return Task


    def list(self, filter: TaskFilters) -> list[Task]:
        """Lista as tarefas de um usuário com filtros opcionais."""

        consultation = self._session.query(Task).filter(
            Task.user_id == filter.user_id
        )

        if filter.status is not None:
            consultation = consultation.filter(
                Task.status == filter.status.value
            )

        if filter.priority is not None:
            consultation = consultation.filter(
                Task.priority == filter.priority.value
            )

        if filter.deadline_at is not None:
            consultation = consultation.filter(
                Task.deadline.isnot(None),
                Task.deadline <= filter.deadline_at
            )

        if filter.search:
            consultation = consultation.filter(
                Task.title.icontains(filter.search, autoescape=True)
            )

        return consultation.order_by(
            Task.created_at.desc(),
            Task.id.desc()
        ).all()
