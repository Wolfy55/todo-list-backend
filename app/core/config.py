"""Configuração da aplicação, lida do ambiente (arquivo `.env`)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()
_STANDART_ORIGINS = "http://loalhost:5173,http://127.0.0.1:5173"

class InvalidConfiguration(RuntimeError):
    """Falta (ou está errada) uma variável de ambiente obrigatória."""


@dataclass(frozen=True)
class Settings:
    """Parâmetros de execução da aplicação."""

    DATABASE_URL: str = ""
    JWT_SECRET: str = ""
    JWT_EXPIRE_MINUTES: int = 120
    allowed_origins: tuple[str, ...] = tuple(_STANDART_ORIGINS.split(","))

    @classmethod
    def from_environment(cls) -> Settings:
        """Monta a configuração a partir das variáveis de ambiente."""
        origins = os.getenv("CORS_ORIGINS", _STANDART_ORIGINS)
        return cls(
            DATABASE_URL=os.getenv("DATABASE_URL", "").strip(),
            JWT_SECRET=os.getenv("JWT_SECRET", ""),
            JWT_EXPIRE_MINUTES=int(os.getenv("JWT_EXPIRE_MINUTES", "120")),
            # "a, b, c" -> ("a", "b", "c"), ignorando itens vazios.
            allowed_origins = tuple(
                origin.strip() for origin in origins.split(",") if origin.strip()
            ),
        )

    @property
    def db_url(self) -> str:
        """URL de conexão usada pelo SQLAlchemy, lida de `DATABASE_URL`."""
        if not self.DATABASE_URL:
            raise InvalidConfiguration(
                "DATABASE_URL não definida. Copie o arquivo .env.example para .env "
                "e deixe ativo um dos dois caminhos: SQLite (local) ou PostgreSQL no Render."
            )
        return self.DATABASE_URL

    def jwt_secret(self) -> str:
        """Devolve a variável de ambiente JWT_SECRET, ou explica como criá-la."""
        if len(self.JWT_SECRET) < 32:
            raise InvalidConfiguration(
                "JWT_SECRET ausente ou curto demais (mínimo 32 caracteres). "
                "Gere um com: python -c \"import secrets; print(secrets.token_hex(32))\" "
                "e coloque no arquivo .env."
            )
        return self.JWT_SECRET


@lru_cache
def get_settings() -> Settings:
    """Devolve a configuração da aplicação, carregada uma única vez."""
    return Settings.from_environment()