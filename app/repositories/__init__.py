"""Repositórios: a única camada que conversa com o banco de dados.

A regra é: serviço não sabe SQL, rota não sabe banco. Quem precisa de dados
pede a um repositório.
"""

from app.repositories.base import BaseRepository
from app.repositories.task import TaskRepository, TaskFilters, TasksPage
from app.repositories.user import UserRepository

__all__ = [
    "TaskFilters",
    "TasksPage",
    "BaseRepository",
    "TaskRepository",
    "UserRepository",
]