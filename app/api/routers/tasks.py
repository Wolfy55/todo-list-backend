"""Endpoints de tarefas: todos exigem login.

O dono das tarefas é SEMPRE quem está autenticado (vem do token). Não existe
mais `userId` na URL nem no corpo: antes, bastava trocar esse número para
ler, alterar ou apagar a tarefa de outra pessoa.
Os nomes públicos dos parâmetros continuam em camelCase (`deadlineAt`), e do lado do Python são `snake_case` - o `alias` faz a ponte
"""
from datetime import date
from typing import Annotated
from fastapi import APIRouter, Depends, Query, status, Response
from app.api.dependencies import CurrentUser, get_task_service
from app.models.enums import TaskPriority, TaskStatus
from app.repositories import TaskFilters
from app.schemas import TaskCreate, TaskOut, TaskUpdate
from app.services import TaskChanges, TaskService

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
    responses={401: {"description": "Sem token, ou token inválido/expirado"}},
)

Service = Annotated[TaskService, Depends(get_task_service)]
_ANSWERS_OF_A_QUESTION = {
    403: {"description": "A Tarefa pertence a outro usuário"},
    404: {"description": "Tarefa não encontrada"},
}

def set_up_changes(datas: TaskUpdate) -> TaskChanges:
    """Converte o corpo do PATCH em alterações de domínio."""
    return TaskChanges(**datas.model_dump(exclude_unset=True))

@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="Criar tarefa",
)

def create_task(data: TaskCreate, user: CurrentUser, service: Service) -> TaskOut:
    """Cria uma tarefa para o usuário logado. Nasce sempre pendente."""
    return service.create(
        user_id=user.id,
        title=data.title,
        priority=data.priority,
        deadline=data.deadline,
    )

@router.get(
    "",
    response_model=list[TaskOut],
    summary="Listar as tarefas do usuário logado",
)

def list_tasks(
    user: CurrentUser,
    service: Service,
    response: Response,
    task_status: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority: Annotated[TaskPriority | None, Query()] = None,
    deadline_at: Annotated[
        date | None,
        Query(alias="deadlineAt", description="Somente tarefas com prazo até esta data"),
    ] = None,
    search: Annotated[
        str | None,
        Query(max_length=200, description="Texto contido no título (sem diferenciar maiúsculas)"),
    ] = None,
) -> list[TaskOut]:
    """Lista as tarefas do usuário logado, das mais recentes para as mais antigas."""
    filter = TaskFilters(
        user_id=user.id,
        status=task_status,
        priority=priority,
        deadline_at=deadline_at,
        search=(search or "").strip() or None,
    )
    tasks = service.list(filter)
    response.headers["X-Total-Count"] = str(len(tasks))
    return tasks

@router.get(
    "/{task_id}",
    response_model=TaskOut,
    summary="Consultar uma tarefa",
    responses=_ANSWERS_OF_A_QUESTION,
)

def search_task(task_id: int, user: CurrentUser, service: Service) -> TaskOut:
    """Devolve uma tarefa do usuário logado."""
    return service.search(task_id, user.id)

@router.patch(
    "/{task_id}",
    response_model=TaskOut,
    summary="Atualizar tarefa",
    responses=_ANSWERS_OF_A_QUESTION,
)

def update_task(
    task_id: int, data: TaskUpdate, user: CurrentUser, service: Service
) -> TaskOut:
    """Atualiza parcialmente uma tarefa.
    quando o status muda, a data de conclusão é
    ajustada pela própria tarefa, conforme a RN-03
    """
    return service.update(task_id, user.id, set_up_changes(data))


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remover tarefa",
    responses=_ANSWERS_OF_A_QUESTION,
)
def remove_task(task_id: int, user: CurrentUser, service: Service) -> Response:
    """Remove uma tarefa definitivamente."""
    service.remove(task_id, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)