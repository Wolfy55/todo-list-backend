"""Utilitários de data e hora usados em mais de uma camada."""

from datetime import datetime, timezone

def now_utc() -> datetime:
    """Devolve a data e hora atual em UTC, com timezone definido"""
    return datetime.now(timezone.utc)

def to_utc(value: datetime) -> datetime:
    """Garante o fuso UTC numa data/hora lida do banco.

    O SQLite não guarda fuso e devolve a data "sem fuso". Como a aplicação
    sempre grava em UTC, uma data sem fuso só pode estar em UTC. Sem isto,
    comparar com `agora_utc()` daria erro.
    """
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)