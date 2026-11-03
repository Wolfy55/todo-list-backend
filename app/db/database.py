"""Infraestrutura de banco: engine, fábrica de sessões e a classe Base do ORM."""
from __future__ import annotations

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings


def _engine_options(url: str) -> dict[str, Any]:
    """O SQLAlchemy precisa de opções diferentes para SQLite e PostgreSQL."""
    if url.startswith("sqlite"):
        return {
            "connect_args": {"check_same_thread": False},
            "poolclass": StaticPool,
        }
    return {"pool_pre_ping": True}


_url = get_settings().db_url
engine = create_engine(_url, echo=False, **_engine_options(_url))
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


def create_tables() -> None:
    """Cria as tabelas do banco de dados, caso não existam."""
    from app import models  # noqa: F401  (registra os modelos no metadata)

    Base.metadata.create_all(bind=engine)


def get_session() -> Generator[Session, None, None]:
    """Fornece uma sessão de banco de dados para uso em um contexto `with` ou como dependência do FastAPI."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()