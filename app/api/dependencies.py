"""Provedores de dependência: montam os objetos que as rotas usam.

Concentrar a montagem aqui tem um efeito prático: a rota declara que precisa
de um `UserService` e não sabe quantas peças existem por trás dele. Se
amanhã o serviço passar a receber um colaborador novo, muda este módulo — e
nenhuma rota.
"""
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import BcryptHasher, JWTTokenService, PasswordHasher
from app.db.database import get_session
from app.repositories import UserRepository
from app.services import UserService


def get_hasher() -> PasswordHasher:
    """Implementação de hash usada pela aplicação.

    Declarada como dependência — e não instanciada direto no serviço — para
    poder ser substituída nos testes por uma implementação instantânea.
    """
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