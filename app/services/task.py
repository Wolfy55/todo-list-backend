"""Operações sobre as tarefas do usuário autenticado."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from typing import Any
from app.core.exceptions import AcessNotAuthorized, TaskNotFound
from app.models import Task
from app.models.enums import TaskPriority, TaskStatus
from app.repositories import TaskRepository, TaskFilters

NOT_INFORMED: Any = object()
@dataclass(frozen=True)
class TaskChanges:
    """Campos que um PATCH pediu para alterar."""
    title: Any = NOT_INFORMED
    status: Any = NOT_INFORMED
    priority: Any = NOT_INFORMED
    deadline: Any = NOT_INFORMED
    def informed(self, field: str) -> bool:
        return getattr(self, field) is not NOT_INFORMED
    
class TaskService:
    """Operações sobre as tarefas do usuário autenticado.

    Toda operação recebe o id de quem está pedindo. Isso não é desconfiança
    exagerada: é a única forma de garantir que ninguém leia, altere ou apague
    a tarefa de outra pessoa só por adivinhar um id.
    """

    def __init__(self, tasks: TaskRepository) -> None:
        self._tasks = tasks

    def create(
        self,
        user_id: int,
        title: str,
        priority: TaskPriority,
        deadline: date | None,
    ) -> Task:
        """Cria uma tarefa para o usuário autenticado."""
        task = Task(
            user_id=user_id,
            title=title,
            priority=priority,
            deadline=deadline,
        )
        return self._tasks.save(task)

    def list(self, filter: TaskFilters) -> list[Task]:
        """Lista as tarefas do usuário autenticado."""
        return self._tasks.list(filter)

    def search(self, task_id: int, user_id: int) -> Task:
        """Devolve uma tarefa do usuário."""
        task = self._tasks.get_by_id(task_id)
        if task is None:
            raise TaskNotFound()
        if not task.belongs_to(user_id):
            raise AcessNotAuthorized()
        return task

    def update(
            self, task_id: int, user_id: int, changes: TaskChanges
    ) -> Task:
        """Aplica as alterações informadas e devolve a tarefa atualizada."""
        task = self.search(task_id, user_id)
        if changes.informed("title"):
            task.title = changes.title
        if changes.informed("priority"):
            task.priority = changes.priority
        if changes.informed("deadline"):
            task.deadline = changes.deadline
        if changes.informed("status"):
            task.set_status(TaskStatus(changes.status))
        return self._tasks.save(task)

    def remove(self, task_id: int, user_id: int) -> None:
        """Remove a tarefa definitivamente."""
        self._tasks.remove(self.search(task_id, user_id))