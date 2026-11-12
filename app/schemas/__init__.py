"""Schemas Pydantic: o contrato de entrada e saída da API.

Aqui mora a tradução entre dois mundos de nomenclatura. O Python escreve
`created_at`; o JSON que o front-end consome espera `createdAt`. A conversão
acontece **na borda**, que é o lugar dela: o domínio fala Python idiomático e
estes schemas fazem a tradução automaticamente, pelo `alias_generator`.
`populate_by_name=True` mantém a compatibilidade: a API aceita tanto o nome em
camelCase quanto o nome em Python na entrada.
"""

from app.schemas.base import InputSchema, OutputSchema, UTCDateTime
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.schemas.user import SessionOut, UserCreate, UserLogin, UserOut

__all__ = [
    "UTCDateTime"
    "InputSchema",
    "OutputSchema",
    "SessionOut",
    "TaskCreate",
    "TaskOut",
    "TaskUpdate",
    "UserCreate",
    "UserLogin",
    "UserOut",
]