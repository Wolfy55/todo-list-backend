"""Entidade User: dados e regras de quem usa o sistema."""
from __future__ import annotations
from typing import TYPE_CHECKING
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship, validates
from app.core.dates import now_utc
from app.models.enums import TaskStatus
from app.core.exceptions import InvalidValue
from app.core.security import PasswordHasher
from app.db.database import Base

if TYPE_CHECKING:  # só para anotações de tipo; evita importação circular
    from app.models.task import Task


class User(Base):
    """Usuário do sistema, dono de um conjunto de tarefas."""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), nullable=False, unique=True, index=True)
    # O hash é privado: nenhuma camada acima precisa — nem deve — ler este
    # valor. Quem quiser conferir uma senha usa `password_matches`.
    _password_hash = Column("password_hash", String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)
    tasks = relationship(
        "Task",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __init__(self, *, name: str, email: str) -> None:
        """Cria um usuário ainda sem senha definida."""
        self.name = name
        self.email = self.normalize_email(email)

    @staticmethod
    def normalize_email(email: str) -> str:
        """Padroniza o e-mail antes de gravar ou comparar."""
        return email.strip().lower()

    def set_password(self, password: str, hasher: PasswordHasher) -> None:
        """Grava a senha em forma de hash, descartando a anterior (se houver)."""
        self._password_hash = hasher.generate(password)

    def pending_tasks(self) -> list[Task]:
        """Tarefas do usuário que aida não foram concluídas."""
        return [
            task
            for task in self.tasks
            if task.status is TaskStatus.PENDING
        ]

    def password_matches(self, password: str, hasher: PasswordHasher) -> bool:
        """Informa se a senha apresentada corresponde à cadastrada."""
        return hasher.verify(password, self._password_hash)

    @validates("name")
    def _validate_name(self, _key: str, value: str) -> str:
        if not value or not value.strip():
            raise InvalidValue("O nome do usuário não pode ficar vazio.")
        return value.strip()

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"