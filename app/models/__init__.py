"""Modelos de domínio: as entidades do sistema, com seus dados e suas regras.

Cada entidade é responsável por manter o próprio estado válido: o `User`
normaliza o próprio e-mail e só aceita a senha em forma de hash; a `Task`
nasce sempre pendente e não deixa ninguém mudar o status de fora.
"""

# Importing the entities here registers their tables with SQLAlchemy and
# allows imports such as `from app.models import Task`.
from app.models.task import Task
from app.models.user import User

__all__ = ["Task", "User"]