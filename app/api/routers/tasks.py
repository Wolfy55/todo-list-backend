"""Endpoints de tarefas: todos exigem login.

O dono das tarefas é SEMPRE quem está autenticado (vem do token). Não existe
mais `userId` na URL nem no corpo: antes, bastava trocar esse número para
ler, alterar ou apagar a tarefa de outra pessoa.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status, Response

from app.api.dependencies import CurrentUser, get_task_service
from app.schemas import TaskCreate, TaskOut
from app.services import TaskService

router = APIRouter(
    prefix="/tasks",
    tags=["Tarefas"],
    responses={401: {"description": "Sem token, ou token inválido/expirado"}},
)

Service = Annotated[TaskService, Depends(get_task_service)]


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

def list_tasks(user: CurrentUser, service: Service, response: Response) -> list[TaskOut]:
    """Lista as tarefas do usuário logado, das mais recentes para as mais antigas."""
    tasks = service.list(user.id)
    response.headers["X-Total-Count"] = str(len(tasks))
    return tasks