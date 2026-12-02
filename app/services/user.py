"""Operações de cadastro e login de usuários."""
from __future__ import annotations

from dataclasses import dataclass

from app.core.exceptions import (
    EmailAlreadyRegistered,
    InvalidCredentials,
    InvalidToken,
)
from app.core.security import IssuedToken, JWTTokenService, PasswordHasher
from app.models import User
from app.repositories import UserRepository


@dataclass(frozen=True)
class LoginSession:
    """Resultado de um login bem-sucedido: quem entrou e o token emitido."""

    user: User
    token: IssuedToken


class UserService:
    """Operações de cadastro e autenticação de usuários."""

    def __init__(
        self,
        repository: UserRepository,
        hasher: PasswordHasher,
        tokens: JWTTokenService | None = None,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._tokens = tokens

    def register(self, name: str, email: str, password: str) -> User:
        """Cadastra um usuário com a senha protegida por hash."""
        if self._repository.email_exists(email):
            raise EmailAlreadyRegistered()
        user = User(name=name, email=email)
        user.set_password(password, self._hasher)  # RN-05
        return self._repository.save(user)

    def authenticate(self, email: str, password: str) -> User:
        """Confere as credenciais e devolve o usuário correspondente."""
        user = self._repository.get_by_email(email)
        if user is None or not user.password_matches(password, self._hasher):
            raise InvalidCredentials()
        return user

    def login(self, email: str, password: str) -> LoginSession:
        """Autentica e emite o token de acesso."""
        user = self.authenticate(email, password)
        return LoginSession(user=user, token=self._require_tokens().issue(user.id))

    def user_from_token(self, token: str) -> User:
        """Devolve o usuário dono do token, ou levanta `InvalidToken`.

        O token pode ser válido e o usuário já ter sido removido; nesse caso a
        sessão também é inválida.
        """
        user_id = self._require_tokens().read(token)
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise InvalidToken()
        return user

    def _require_tokens(self) -> JWTTokenService:
        if self._tokens is None:
            raise RuntimeError("UserService foi montado sem emissor de tokens.")
        return self._tokens