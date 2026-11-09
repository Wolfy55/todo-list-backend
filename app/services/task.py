"""Operações sobre as tarefas do usuário autenticado."""

from __future__ import annotations

from datetime import date

from app.models import Task
from app.models.enums import TaskPriority
from app.repositories import TaskRepository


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

    def list(self, user_id: int) -> list[Task]:
        """Lista as tarefas do usuário autenticado."""
        return self._tasks.list(user_id)