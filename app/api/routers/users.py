"""Endpoints de usuário: cadastro, login e "Quem sou eu".

A rota traduz HTTP em uma chamada de serviço e devolve o resultado. Não há¡ consulta ao banco, `if` de regra de negócio nem `raise HTTPException`: os erros de negócio sobem como exceções de domínio e são convertidos em código de status por `main.py`.
"""
from typing import Annotated
from fastapi import APIRouter, Depends, status
from app.api.dependencies import get_user_service, CurrentUser, get_password_service
from app.schemas import(
    ForgotPasswordIn,
    MessageOut,
    ResetPasswordIn,
    SessionOut,
    UserCreate,
    UserLogin,
    UserOut,
)
from app.services import UserService, PasswordService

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

@router.post(
    "/esqueci-senha",
    response_model=MessageOut,
    summary="Pedir o link para redefinir a senha",
    responses={503: {"description": "O serviço de e-mail não respondeu"}},
)
def forgot_password(
    data: ForgotPasswordIn,
    service: Annotated[
        PasswordService,
        Depends(get_password_service),
    ],
) -> MessageOut:
    """Envia um link de redefinição, se o e-mail estiver cadastrado.

    A resposta é a MESMA exista ou não a conta: não revela quem tem cadastro.
    """
    service.request_reset(data.email)

    return MessageOut(
        message=(
            "Se o e-mail estiver cadastrado, você vai receber "
            "um link para criar uma nova senha."
        )
    )


@router.post(
    "/redefinir-senha",
    response_model=MessageOut,
    summary="Criar uma nova senha com o link do e-mail",
    responses={422: {"description": "Link inválido, vencido ou já usado"}},
)
def reset_password(
    data: ResetPasswordIn,
    service: Annotated[
        PasswordService,
        Depends(get_password_service),
    ],
) -> MessageOut:
    """Troca a senha usando o token do link. Cada link funciona uma vez só."""
    service.reset_password(data.token, data.new_password)

    return MessageOut(
        message="Senha alterada. Entre com a nova senha."
    )