"""Acesso aos dados de tarefa: filtros, ordenação e paginação."""
from __future__ import annotations
from sqlalchemy import case
from dataclasses import dataclass
from datetime import date
from app.models import Task
from app.models.enums import TaskPriority, TaskStatus, orderField, Order
from app.repositories.base import BaseRepository

@dataclass(frozen=True)
class TaskFilters:
    """Critérios de uma consulta de tarefas."""

    user_id: int
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    deadline_at: date | None = None
    search: str | None = None
    order_by: orderField = orderField.CREATED_IN
    order: Order = Order.DESC
    limit: int = 100
    displacement: int = 0



@dataclass(frozen=True)
class TasksPage:
    """Resultado de uma consulta paginada de tarefas."""

    tasks: list[Task]
    total: int

class TaskRepository(BaseRepository[Task]):
    """Acesso aos dados de tarefa."""
    _ORDER_BY_PRIORITY = case(
        TaskPriority.weights_map(),
        value=Task.priority,
        else_=99,
    )
    
    @property
    def model(self) -> type[Task]:
        return Task

    def _order_column(self, field: orderField):
        """Devolve a expressão SQLQ correspondente ao campo de ordenação."""

        columns = {
            orderField.CREATED_IN: Task.created_at,
            orderField.DEADLINE:  Task.deadline,
            orderField.PRIORITY: self._ORDER_BY_PRIORITY,
        }
        return columns[field]
    

def list(self, filters: TaskFilters) -> TasksPage:
    """Lista tarefas com filtros, ordenação e paginação."""

    consultation = self._session.query(Task).filter(
        Task.user_id == filters.user_id
    )

    if filters.status is not None:
        consultation = consultation.filter(
            Task.status == filters.status.value
        )

    if filters.priority is not None:
        consultation = consultation.filter(
            Task.priority == filters.priority.value
        )

    if filters.deadline_at is not None:
        consultation = consultation.filter(
            Task.deadline.isnot(None),
            Task.deadline <= filters.deadline_at
        )

    if filters.search:
        consultation = consultation.filter(
            Task.title.icontains(filters.search, autoescape=True)
        )

    total = consultation.order_by(None).count()

    column = self._order_column(filters.order_by)

    ordering = [
        column.desc() if filters.order is Order.DESC else column.asc()
    ]

    if filters.order_by is orderField.DEADLINE:
        ordering.insert(
            0,
            case((Task.deadline.is_(None), 1), else_=0)
        )

    ordering.append(Task.id.desc())

    tasks = (
        consultation
        .order_by(*ordering)
        .offset(filters.displacement)
        .limit(filters.limit)
        .all()
    )

    return TasksPage(tasks=tasks, total=total)
