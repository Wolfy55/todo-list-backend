"""Contrato JSON de usuário e de sessão (login)."""
from pydantic import EmailStr, Field, field_validator

from app.core.security import PASSWORD_BYTES_LIMIT
from app.schemas.base import InputSchema, OutputSchema, UTCDateTime


class UserCreate(InputSchema):
    """Dados recebidos no cadastro de usuário."""

    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6)

    @field_validator("password")
    @classmethod
    def _password_fits_bcrypt(cls, password: str) -> str:
        """O bcrypt só aceita até 72 bytes — conferido em BYTES, não letras."""
        if len(password.encode("utf-8")) > PASSWORD_BYTES_LIMIT:
            raise ValueError(f"A senha pode ter no máximo {PASSWORD_BYTES_LIMIT} bytes.")
        return password


class UserLogin(InputSchema):
    """Credenciais recebidas no login."""

    email: EmailStr
    password: str


class UserOut(OutputSchema):
    """Dados devolvidos sobre um usuário.

    Não declara a senha nem o hash — é o schema de saída que garante que eles
    nunca saiam da API, independentemente do que exista no modelo.
    """

    id: int
    name: str
    email: EmailStr
    created_at: UTCDateTime


class SessionOut(OutputSchema):
    """Resposta do login: o token de acesso e quem está logado.

    O cliente guarda `accessToken` e o envia em toda requisição protegida, no
    cabeçalho `Authorization: Bearer <accessToken>`.
    """

    access_token: str
    token_type: str = "bearer"
    expires_at: UTCDateTime
    user: UserOut
    
# ------------------------------------------------------
# Recuperação de senha
# ------------------------------------------------------

class ForgotPasswordIn(InputSchema):
    """Pedido do link de redefinição."""

    email: EmailStr


class ResetPasswordIn(InputSchema):
    """O token que veio no link e a senha nova."""

    token: str = Field(min_length=1)
    new_password: str = Field(min_length=6)

    @field_validator("new_password")
    @classmethod
    def _password_fits_bcrypt(cls, password: str) -> str:
        """Mesma regra do cadastro: até 72 bytes."""
        if len(password.encode("utf-8")) > PASSWORD_BYTES_LIMIT:
            raise ValueError(
                f"A senha pode ter no máximo {PASSWORD_BYTES_LIMIT} bytes."
            )

        return password


class MessageOut(OutputSchema):
    """Resposta que traz só uma frase, pronta para mostrar na tela."""

    message: str