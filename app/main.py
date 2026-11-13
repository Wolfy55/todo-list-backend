"""Ponto de entrada: cria o app, registra as rotas e traduz erros em HTTP."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.routers import tasks, users
from app.core.config import get_settings
from app.core.exceptions import (
    AcessNotAuthorized,
    BusinessRuleViolated,
    DomainError,
    EmailAlreadyRegistered,
    NotAuthenticated,
    ResourceNotFound,
)
from app.db.database import create_tables

# Cada família de erro de domínio corresponde a um código HTTP. A ordem
# importa: vale o primeiro tipo que casar, do mais específico ao mais geral.
STATUS_BY_ERROR: tuple[tuple[type[DomainError], int], ...] = (
    (ResourceNotFound, 404),
    (EmailAlreadyRegistered, 409),
    (NotAuthenticated, 401),
    (AcessNotAuthorized, 403),
    (BusinessRuleViolated, 422),
    (DomainError, 400),
)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Confere a configuração e prepara o banco na subida da aplicação.

    `jwt_secret()` é chamado aqui de propósito: sem `JWT_SECRET`, a API se
    recusa a subir com uma mensagem explicando o que fazer — em vez de subir
    e só falhar no primeiro login.
    """
    get_settings().jwt_secret()
    create_tables()
    yield


app = FastAPI(
    title="Todo List API",
    description="Backend do ToDo List — curso Desenvolvedor Full Stack (SENAC).",
    version="0.10.0",
    lifespan=lifespan,
)


@app.exception_handler(DomainError)
async def handle_domain_error(
    _request: Request, exception: DomainError
) -> JSONResponse:
    """Converte qualquer erro de domínio na resposta HTTP correspondente."""
    code = next(
        (code for kind, code in STATUS_BY_ERROR if isinstance(exception, kind)), 400
    )
    # O padrão HTTP pede que toda resposta 401 diga COMO se autenticar.
    headers = {"WWW-Authenticate": "Bearer"} if code == 401 else None
    return JSONResponse(
        status_code=code, content={"detail": exception.message}, headers=headers
    )


def _validation_message(error: dict[str, Any]) -> tuple[str, str]:
    """Traduz um erro do Pydantic em (campo, mensagem em português)."""
    field = str(error["loc"][-1]) if error.get("loc") else "dados"
    error_type = error.get("type", "")
    ctx = error.get("ctx", {})
    messages = {
        "missing": f"O campo '{field}' é obrigatório.",
        "string_too_short": f"O campo '{field}' precisa ter pelo menos "
        f"{ctx.get('min_length')} caractere(s).",
        "string_too_long": f"O campo '{field}' pode ter no máximo "
        f"{ctx.get('max_length')} caracteres.",
        "enum": f"Valor inválido para '{field}'. Valores aceitos: "
        f"{str(ctx.get('expected', '')).replace(' or ', ' ou ')}.",
        "date_parsing": f"Data inválida em '{field}'. Use o formato AAAA-MM-DD.",
        "date_from_datetime_parsing": f"Data inválida em '{field}'. Use o formato AAAA-MM-DD.",
        "int_parsing": f"O campo '{field}' precisa ser um número inteiro.",
        "greater_than_equal": f"O campo '{field}' precisa ser no mínimo {ctx.get('ge')}.",
        "less_than_equal": f"O campo '{field}' pode ser no máximo {ctx.get('le')}.",
        "json_invalid": "O corpo da requisição não é um JSON válido.",
    }
    if error_type == "value_error":
        if field == "email":
            return field, "E-mail inválido."
        # Mensagens dos nossos próprios validadores já estão em português.
        return field, str(error.get("msg", "")).removeprefix("Value error, ")
    return field, messages.get(error_type, f"Valor inválido em '{field}'.")


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    _request: Request, exception: RequestValidationError
) -> JSONResponse:
    """Responde 422 com `detail` sempre em TEXTO, em português."""
    errors = [
        {"field": field, "message": message}
        for field, message in map(_validation_message, exception.errors())
    ]
    return JSONResponse(
        status_code=422,
        content={
            "detail": errors[0]["message"] if errors else "Dados inválidos.",
            "errors": errors,
        },
    )


app.include_router(users.router)
app.include_router(tasks.router)


@app.get("/", tags=["Status"], summary="Verificar se a API está no ar")
def root() -> dict[str, str]:
    """Confirma que a API está no ar e indica onde está a documentação."""
    return {"message": "Todo List API no ar", "documentation": "/docs"}




#desenvolvido por Gabriel O. Freitas