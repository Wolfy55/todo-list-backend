from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routers import analytics, tasks, users
from app.core.config import get_settings
from app.core.exceptions import AcessNotAuthorized, BusinessRuleViolated, DomainError, EmailAlreadyRegistered, NotAuthenticated, ResourceNotFound, EmailSendingFailed
from app.db.database import create_tables

STATUS_BY_ERROR = ((ResourceNotFound,404),(EmailAlreadyRegistered,409),(NotAuthenticated,401),(AcessNotAuthorized,403),(BusinessRuleViolated,422),(DomainError,400), (EmailSendingFailed,503))

@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    get_settings().jwt_secret(); create_tables(); yield
    
app = FastAPI(title="Todo List API",
              description="Task management API with JWT authentication and productivity analytics",
              version="1.0.0",
              lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=list(get_settings().allowed_origins), allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
@app.exception_handler(DomainError)
async def handle_domain_error(_request: Request, exception: DomainError) -> JSONResponse:
    code = next((code for kind,code in STATUS_BY_ERROR if isinstance(exception,kind)),400)
    return JSONResponse(status_code=code, content={"detail":exception.message}, headers={"WWW-Authenticate":"Bearer"} if code==401 else None)
def _validation_message(error: dict[str, Any]) -> tuple[str,str]:
    field = str(error["loc"][-1]) if error.get("loc") else "dados"; typ=error.get("type",""); ctx=error.get("ctx",{})
    messages={"missing":f"O campo '{field}' é obrigatório.","string_too_short":f"O campo '{field}' precisa ter pelo menos {ctx.get('min_length')} caractere(s).","string_too_long":f"O campo '{field}' pode ter no máximo {ctx.get('max_length')} caracteres.","enum":f"Valor inválido para '{field}'.","date_parsing":f"Data inválida em '{field}'. Use AAAA-MM-DD.","date_from_datetime_parsing":f"Data inválida em '{field}'. Use AAAA-MM-DD.","int_parsing":f"O campo '{field}' precisa ser inteiro.","greater_than_equal":f"O campo '{field}' precisa ser no mínimo {ctx.get('ge')}.","less_than_equal":f"O campo '{field}' pode ser no máximo {ctx.get('le')}.","json_invalid":"O corpo não é um JSON válido."}
    if typ=="value_error": return field,str(error.get("msg","")).removeprefix("Value error, ")
    return field,messages.get(typ,f"Valor inválido em '{field}'.")
@app.exception_handler(RequestValidationError)
async def handle_validation_error(_request: Request, exception: RequestValidationError) -> JSONResponse:
    errors=[{"field":f,"message":m} for f,m in map(_validation_message,exception.errors())]
    return JSONResponse(status_code=422,content={"detail":errors[0]["message"] if errors else "Dados inválidos.","errors":errors})
app.include_router(users.router); app.include_router(tasks.router); app.include_router(analytics.router)
@app.get("/", tags=["Status"])
def root() -> dict[str,str]: return {"message":"Todo List API is running","documentation":"/docs"}
@app.get("/health", tags=["Status"])
def health() -> dict[str,str]: return {"status":"ok"}
