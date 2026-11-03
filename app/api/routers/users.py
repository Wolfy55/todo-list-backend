"""Endpoints de usuário: cadastro.

A rota traduz HTTP em uma chamada de serviço e devolve o resultado. Não há
consulta ao banco, `if` de regra de negócio nem `raise HTTPException`.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_user_service
from app.schemas import UserCreate, UserOut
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