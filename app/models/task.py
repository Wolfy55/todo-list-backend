"""Entidade Task: dados e regras de uma tarefa."""
from __future__ import annotations
from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, validates
from sqlalchemy.ext.hybrid import hybrid_property
from app.core.dates import now_utc
from app.core.exceptions import InvalidValue, ObrigatoryTitle
from app.db.database import Base
from app.models.enums import TaskPriority, TaskStatus


class Task(Base):
    """Tarefa pertencente a um usuário."""
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    _status = Column("status", String(20), nullable=False)
    priority = Column(String(20), nullable=False)
    deadline = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)
    updated_at = Column(
        DateTime(timezone=True), nullable=False, default=now_utc, onupdate=now_utc
    )
    _completed_at = Column("completed_at", DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="tasks")

    def __init__(
        self,
        *,
        user_id: int,
        title: str,
        priority: TaskPriority | str = TaskPriority.MEDIUM,
        deadline: date | None = None,
    ) -> None:
        """Cria uma tarefa sempre pendente e sem data de conclusão."""
        self.user_id = user_id
        self.title = title
        self.priority = priority
        self.deadline = deadline
        self._status = TaskStatus.PENDING.value
        self._completed_at = None

# ------------------------------------------------------------------ leitura

    @hybrid_property
    def status(self) -> TaskStatus:
        """Status atual, como membro do enum. Somente leitura.
        """
        return TaskStatus(self._status)

    @status.expression
    def status(cls):
        """Versão da propriedade usada dentro de consultas SQL."""
        return cls._status

    @property
    def completed_at(self) -> datetime | None:
        """Momento da conclusão, ou `None` se a tarefa está pendente."""
        return self._completed_at

# ----------------------------------------------------------------- operações

    def complete(self, now: datetime | None = None) -> None:
        """Conclui a tarefa e registra o momento."""
        if self.status is TaskStatus.COMPLETED:
            return
        self._status = TaskStatus.COMPLETED.value
        self._completed_at = now or now_utc()

    def reopen(self) -> None:
        """Devolve a tarefa para pendente e apaga a data de conclusão."""
        if self.status is TaskStatus.PENDING:
            return
        self._status = TaskStatus.PENDING.value
        self._completed_at = None

    def set_status(
        self, new_status: TaskStatus | str, now: datetime | None = None
    ) -> None:
        """Aplica o status informado pela operção correspondente."""
        status = TaskStatus(new_status)
        if status is TaskStatus.COMPLETED:
            self.complete(now)
        else:
            self.reopen()

    def belongs_to(self, user_id: int) -> bool:
        """Informa se a tarefa é de um determinado usuário."""
        return self.user_id == user_id

# ----------------------------------------------------------------- validação

    @validates("title")
    def _validate_title(self, _key: str, value: str) -> str:
        """Recusa título vazio, aqui e em qualquer ponto do programa."""
        if value is None or not value.strip():
            raise ObrigatoryTitle()
        return value.strip()

    @validates("priority")
    def _validate_priority(self, _key: str, value: object) -> str:
        """Aceita o enum ou o texto correspondente, e grava sempre o texto."""
        try:
            return TaskPriority(value).value
        except ValueError as error:
            allowed = ", ".join(priority.value for priority in TaskPriority)
            raise InvalidValue(
                f"Prioridade inválida. Valores aceitos: {allowed}."
            ) from error

    def __repr__(self) -> str:
        return (
            f"<Task id={self.id} title={self.title!r} "
            f"status={self._status!r}>"
        )