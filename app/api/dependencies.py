"""Provedores de dependência: montam os objetos que as rotas usam.

Concentrar a montagem aqui tem um efeito prático: a rota declara que precisa
de um `TaskService` e não sabe quantas peças existem por trás dele. Se
amanhã o serviço passar a receber um colaborador novo, muda este módulo — e
nenhuma rota.
"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotAuthenticated
from app.core.security import BcryptHasher, JWTTokenService, PasswordHasher
from app.db.database import get_session
from app.models import User
from app.repositories import TaskRepository, UserRepository
from app.services import TaskService, UserService

_bearer_scheme = HTTPBearer(auto_error=False, description="Token recebido no login")


def get_hasher() -> PasswordHasher:
    """Implementação de hash usada pela aplicação."""
    return BcryptHasher()


def get_tokens() -> JWTTokenService:
    """Emissor/leitor de tokens, com o segredo e a validade da configuração."""
    config = get_settings()
    return JWTTokenService(config.jwt_secret(), config.JWT_EXPIRE_MINUTES)


def get_user_service(
    session: Session = Depends(get_session),
    hasher: PasswordHasher = Depends(get_hasher),
    tokens: JWTTokenService = Depends(get_tokens),
) -> UserService:
    """Serviço de usuários, com repositório, hasher e tokens já injetados."""
    return UserService(UserRepository(session), hasher, tokens)


def get_task_service(
    session: Session = Depends(get_session),
) -> TaskService:
    """Serviço de tarefas, com o repositório de que depende."""
    return TaskService(TaskRepository(session))


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)
    ],
    service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    """Identifica quem está fazendo a requisição, a partir do token."""
    if credentials is None:
        raise NotAuthenticated()
    return service.user_from_token(credentials.credentials)


# Atalho legível para as rotas: `user: CurrentUser`.
CurrentUser = Annotated[User, Depends(get_current_user)]