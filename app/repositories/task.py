from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from sqlalchemy import case, func, or_
from app.models import Task
from app.models.enums import TaskPriority, TaskStatus, OrderField, Order
from app.repositories.base import BaseRepository

@dataclass(frozen=True)
class TaskFilters:
    user_id: int
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    deadline_at: date | None = None
    search: str | None = None
    order_by: OrderField = OrderField.CREATED_AT
    order: Order = Order.DESC
    limit: int = 100
    displacement: int = 0

@dataclass(frozen=True)
class TasksPage:
    tasks: list[Task]
    total: int

class TaskRepository(BaseRepository[Task]):
    @property
    def model(self) -> type[Task]:
        return Task

    def all_of_user(self, user_id: int) -> list[Task]:
        return self._session.query(Task).filter(Task.user_id == user_id).all()

    def list(self, filters: TaskFilters) -> TasksPage:
        query = self._session.query(Task).filter(Task.user_id == filters.user_id)
        if filters.status is not None:
            query = query.filter(Task._status == filters.status.value)
        if filters.priority is not None:
            query = query.filter(Task.priority == filters.priority.value)
        if filters.deadline_at is not None:
            query = query.filter(Task.deadline.isnot(None), Task.deadline <= filters.deadline_at)
        if filters.search:
            query = query.filter(Task.title.ilike(f"%{filters.search}%"))
        total = query.order_by(None).count()
        columns = {
            OrderField.CREATED_AT: Task.created_at,
            OrderField.CREATED_IN: Task.created_at,
            OrderField.DEADLINE: Task.deadline,
            OrderField.PRIORITY: case(TaskPriority.weights_map(), value=Task.priority, else_=99),
        }
        column = columns[filters.order_by]
        ordering = [column.desc() if filters.order is Order.DESC else column.asc()]
        if filters.order_by is OrderField.DEADLINE:
            ordering.insert(0, case((Task.deadline.is_(None), 1), else_=0))
        ordering.append(Task.id.desc())
        rows = query.order_by(*ordering).offset(max(filters.displacement, 0)).limit(min(max(filters.limit, 1), 200)).all()
        return TasksPage(tasks=rows, total=total)
