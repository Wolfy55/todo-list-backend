from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from typing import Any
from app.core.exceptions import AcessNotAuthorized, TaskNotFound
from app.models import Task
from app.models.enums import TaskPriority, TaskStatus
from app.repositories import TaskRepository, TaskFilters, TasksPage

NOT_INFORMED = object()
NOT_PROVIDED = NOT_INFORMED

@dataclass(frozen=True)
class TaskChanges:
    title: Any = NOT_INFORMED
    status: Any = NOT_INFORMED
    priority: Any = NOT_INFORMED
    deadline: Any = NOT_INFORMED
    def informed(self, field: str) -> bool:
        return getattr(self, field) is not NOT_INFORMED

@dataclass(frozen=True)
class Summary:
    total: int
    pending: int
    completed: int

class TaskService:
    def __init__(self, tasks: TaskRepository) -> None:
        self._tasks = tasks

    def create(self, user_id: int, title: str, priority: TaskPriority, deadline: date | None) -> Task:
        return self._tasks.save(Task(user_id=user_id, title=title, priority=priority, deadline=deadline))

    def list(self, filters: TaskFilters) -> TasksPage:
        return self._tasks.list(filters)
    
    def summary(self, user_id: int) -> Summary:
        tasks = self._tasks.all_of_user(user_id)
    
        total = len(tasks)
        completed = sum(
            task.status is TaskStatus.COMPLETED
            for task in tasks
    )
    
        return Summary(
            total=total,
            pending=total - completed,
            completed=completed,
        )

    def search(self, task_id: int, user_id: int) -> Task:
        task = self._tasks.get_by_id(task_id)
        if task is None:
            raise TaskNotFound()
        if not task.belongs_to(user_id):
            raise AcessNotAuthorized()
        return task

    def update(self, task_id: int, user_id: int, changes: TaskChanges) -> Task:
        task = self.search(task_id, user_id)
        if changes.informed("title") and changes.title is not None:
            task.title = changes.title
        if changes.informed("priority") and changes.priority is not None:
            task.priority = changes.priority
        if changes.informed("deadline"):
            task.deadline = changes.deadline
        if changes.informed("status") and changes.status is not None:
            task.set_status(TaskStatus(changes.status))
        return self._tasks.save(task)

    def remove(self, task_id: int, user_id: int) -> None:
        self._tasks.remove(self.search(task_id, user_id))
