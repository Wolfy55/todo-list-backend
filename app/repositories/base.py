"""Base comum a todos os repositórios."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from sqlalchemy.orm import Session

Entity = TypeVar("Entity")


class BaseRepository(ABC, Generic[Entity]):
    """Operações comuns a qualquer repositório.

    Classe abstrata que funciona como interface: obriga cada repositório
    concreto a declarar qual modelo administra e, em troca, entrega prontas as
    operações que não mudam de entidade para entidade. É herança usada para o que
    ela serve — eliminar repetição real, não para criar hierarquia.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    @property
    @abstractmethod
    def model(self) -> type[Entity]:
        """Classe do modelo administrado por este repositório."""

    def get_by_id(self, identifier: int) -> Entity | None:
        """Devolve a entidade com o id informado, ou `None`."""
        return self._session.get(self.model, identifier)

    def save(self, entity: Entity) -> Entity:
        """Persiste a entidade e devolve-a já sincronizada com o banco."""
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def remove(self, entity: Entity) -> None:
        """Apaga a entidade definitivamente."""
        self._session.delete(entity)
        self._session.commit()