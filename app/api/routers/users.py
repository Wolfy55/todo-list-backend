"""Endpoints de usuário: cadastro, login e "Quem sou eu".

A rota traduz HTTP em uma chamada de serviço e devolve o resultado. Não há¡ consulta ao banco, `if` de regra de negócio nem `raise HTTPException`: os erros de negócio sobem como exceções de domínio e são convertidos em código de status por `main.py`.
"""
from typing import Annotated
from fastapi import APIRouter, Depends, status
from app.api.dependencies import get_user_service, CurrentUser
from app.schemas import SessionOut, UserCreate, UserLogin, UserOut
from app.services import UserService

router = APIRouter(prefix="/users", tags=["Users"])
@router.post(
    "",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar usuário",
    responses={409: {"description": "E-mail já cadastrado"}},
)
def register_user(
    data: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)],
) -> UserOut:
    """Cadastra um novo usuário com a senha armazenada como hash."""
    return service.register(data.name, data.email, data.password)

@router.post(
    "/login",
    response_model=SessionOut,
    summary="Entrar (receber o token de acesso)",
    responses={401: {"description": "E-mail ou senha incorretos"}},
)
def enter(
    datas: UserLogin,
    service: Annotated[UserService, Depends(get_user_service)]
) -> SessionOut:
    """Confere e-mail e senha e devolve o token de acesso e o usuário."""
    session = service.login(datas.email, datas.password)
    return SessionOut(
        access_token=session.token.value,
        expires_at=session.token.expires_at,
        user=UserOut.model_validate(session.user),
    )

@router.get(
    "/me",
    response_model=UserOut,
    summary="Consultar o usuário logado",
    responses={401: {"description": "Sem token, ou token inválido/expirado"}},
)
def who_i_am(user: CurrentUser) -> UserOut:
    """Devolve os dados de quem é o dono do token."""
    return user
