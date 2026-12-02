from __future__ import annotations
from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool
from app.core.config import get_settings

def _build_engine(url: str):
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread":False}, poolclass=StaticPool if url in ("sqlite://", "sqlite:///:memory:") else None)
    return create_engine(url, pool_pre_ping=True)
engine = _build_engine(get_settings().db_url)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
Base = declarative_base()
def create_tables() -> None:
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
def get_session() -> Generator[Session,None,None]:
    session=SessionLocal()
    try: yield session
    finally: session.close()
