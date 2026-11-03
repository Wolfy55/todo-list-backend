"""Segurança: proteção de senha e tokens de acesso."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.exceptions import InvalidToken

# O bcrypt só considera os primeiros 72 BYTES da senha (e a versão 5 recusa
# senhas maiores). Em UTF-8 um caractere acentuado ocupa 2 bytes, então o limite
# é conferido em bytes, não em caracteres — ver `schemas.UserCreate`.
PASSWORD_BYTES_LIMIT = 72


class PasswordHasher(ABC):
    """Contrato de quem sabe transformar e conferir senhas."""

    @abstractmethod
    def generate(self, password: str) -> str:
        """Devolve o hash da senha informada."""

    @abstractmethod
    def verify(self, password: str, stored_hash: str) -> bool:
        """Confere se a senha corresponde ao hash gravado."""


class BcryptHasher(PasswordHasher):
    """Implementação de produção, baseada no algoritmo bcrypt."""

    def generate(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")

    def verify(self, password: str, stored_hash: str) -> bool:
        password_bytes = password.encode("utf-8")
        if len(password_bytes) > PASSWORD_BYTES_LIMIT:
            # Nenhuma senha cadastrada passa desse tamanho; responder "não confere"
            # é mais seguro do que deixar o bcrypt lançar um erro inesperado.
            return False
        return bcrypt.checkpw(password_bytes, stored_hash.encode("ascii"))


@dataclass(frozen=True)
class IssuedToken:
    """Um token de acesso recém-criado e o momento em que deixa de valer."""

    value: str
    expires_at: datetime


class JWTTokenService:
    """Emite e confere tokens JWT assinados com HS256."""

    ALGORITHM = "HS256"

    def __init__(self, secret: str, expire_minutes: int) -> None:
        self._secret = secret
        self._lifetime = timedelta(minutes=expire_minutes)

    def issue(self, user_id: int, now: datetime | None = None) -> IssuedToken:
        """Cria um token válido pelo tempo configurado."""
        expires_at = (now or datetime.now(timezone.utc)) + self._lifetime
        payload = {"sub": str(user_id), "exp": expires_at}
        value = jwt.encode(payload, self._secret, algorithm=self.ALGORITHM)
        return IssuedToken(value=value, expires_at=expires_at)

    def read(self, token: str) -> int:
        """Confere assinatura e validade e devolve o id do usuário.

        Raises:
            InvalidToken: token expirado, adulterado ou malformado.
        """
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self.ALGORITHM],
                options={"require": ["sub", "exp"]},
            )
            return int(payload["sub"])
        except jwt.ExpiredSignatureError as error:
            raise InvalidToken("Sessão expirada. Entre novamente.") from error
        except (jwt.InvalidTokenError, ValueError) as error:
            raise InvalidToken() from error