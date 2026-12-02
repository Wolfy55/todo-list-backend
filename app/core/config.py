from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()

DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
DEFAULT_SENDER = "ToDo List <onboarding@resend.dev>"

class InvalidConfiguration(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    DATABASE_URL: str = "sqlite:///./todo_list.db"
    JWT_SECRET: str = ""
    JWT_EXPIRE_MINUTES: int = 120
    ALLOWED_ORIGINS: tuple[str, ...] = tuple(DEFAULT_ORIGINS.split(","))
    RESEND_API_KEY: str = ""
    EMAIL_SENDER: str = DEFAULT_SENDER
    FRONTEND_URL: str = "http://localhost:5173"
    RESET_EXPIRES_MINUTES: int = 30
    
    @classmethod
    def from_environment(cls) -> Settings:
        try:
            expiry = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))
        except ValueError as exc:
            raise InvalidConfiguration(
                "JWT_EXPIRE_MINUTES precisa ser um inteiro."
            ) from exc

        if expiry <= 0:
            raise InvalidConfiguration(
                "JWT_EXPIRE_MINUTES precisa ser maior que zero."
            )

        origins = os.getenv("CORS_ORIGINS", DEFAULT_ORIGINS)

        return cls(
            DATABASE_URL=os.getenv(
                "DATABASE_URL",
                "sqlite:///./todo_list.db"
            ).strip(),
            JWT_SECRET=os.getenv("JWT_SECRET", ""),
            JWT_EXPIRE_MINUTES=expiry,
            ALLOWED_ORIGINS=tuple(
                x.strip() for x in origins.split(",") if x.strip()
            ),
            RESEND_API_KEY=os.getenv("RESEND_API_KEY", "").strip(),
            EMAIL_SENDER=os.getenv("EMAIL_REMETENTE", DEFAULT_SENDER),
            FRONTEND_URL=os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/"),
            RESET_EXPIRES_MINUTES=int(os.getenv("REDEFINICAO_EXPIRA_MINUTOS", "30")),
        )

    @property
    def db_url(self) -> str:
        return self.DATABASE_URL

    @property
    def allowed_origins(self) -> tuple[str, ...]:
        return self.ALLOWED_ORIGINS
    
    def jwt_secret(self) -> str:
        if len(self.JWT_SECRET) < 32:
            raise InvalidConfiguration(
                "JWT_SECRET ausente ou curto. Gere um com: "
                'python -c "import secrets; print(secrets.token_hex(32))" '
                "e configure no .env."
            )

        return self.JWT_SECRET


@lru_cache
def get_settings() -> Settings:
    return Settings.from_environment()