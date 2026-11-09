"""Acesso aos dados de tarefa."""

from __future__ import annotations

from app.models import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    """Acesso aos dados de tarefa."""

    @property
    def model(self) -> type[Task]:
        return Task

    def list(self, user_id: int) -> list[Task]:
        """Lista as tarefas de um usuário, das mais eentes para as mais antigas.
        
        O filtro pelo dono vai na consulta - no `WHERE` -, e não num `if` depois de buscar tudo: o banco só devolve o que é do usuário.
        """
        return (
            self._session.query(Task)
            .filter(Task.user_id == user_id)
            # Desempate pelo id: tarefas criadas no mesmo instante 
            # saem sempre na mesma ordem
            .order_by(Task.created_at.desc(), Task.id.desc())
            .all()
        )