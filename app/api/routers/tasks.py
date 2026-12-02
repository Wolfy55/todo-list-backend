from app.api.dependencies import (
    CurrentUser,
    get_task_service,
    get_analytics_service,
)
from app.schemas import (
    TaskCreate,
    TaskOut,
    TaskUpdate,
    SummaryOut,
    AnalyticsOut,
)
from fastapi import(
    APIRouter, 
    Depends, 
    Query, 
    Response, 
    status,
)
from app.services import (
    TaskChanges,
    TaskService,
    AnalyticsService,
)
from datetime import date
from typing import Annotated
from app.api.dependencies import CurrentUser, get_task_service
from app.core.exceptions import ResourceNotFound
from app.models.enums import TaskPriority, TaskStatus, OrderField, Order
from app.repositories import TaskFilters

router = APIRouter(prefix="/tasks", tags=["Tasks"])

Service = Annotated[TaskService, Depends(get_task_service)]


def _changes(data: TaskUpdate) -> TaskChanges:
    values = data.model_dump(exclude_unset=True)
    return TaskChanges(**values)


@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="Criar tarefa",
)
def create_task(
    data: TaskCreate,
    user: CurrentUser,
    service: Service,
) -> TaskOut:
    return service.create(
        user_id=user.id,
        title=data.title,
        priority=data.priority,
        deadline=data.deadline,
    )


@router.get(
    "",
    response_model=list[TaskOut],
    summary="Listar tarefas",
)
def list_tasks(
    user: CurrentUser,
    service: Service,
    response: Response,
    task_status: Annotated[
        TaskStatus | None,
        Query(alias="status"),
    ] = None,
    priority: TaskPriority | None = None,
    deadline_at: Annotated[
        date | None,
        Query(alias="deadlineAt"),
    ] = None,
    search: Annotated[str | None, Query(max_length=200)] = None,
    order_by: Annotated[
        OrderField,
        Query(alias="orderBy"),
    ] = OrderField.CREATED_AT,
    order: Order = Order.DESC,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[TaskOut]:

    page = service.list(
        TaskFilters(
            user_id=user.id,
            status=task_status,
            priority=priority,
            deadline_at=deadline_at,
            search=(search or "").strip() or None,
            order_by=order_by,
            order=order,
            limit=limit,
            displacement=offset,
        )
    )

    response.headers["X-Total-Count"] = str(page.total)

    return page.tasks

@router.get("/resumo", response_model=SummaryOut, summary="Resumo das tarefas")
def get_summary(
    user: CurrentUser,
    service: Service,
) -> SummaryOut:
    return service.summary(user.id)

@router.get(
    "/analytics",
    response_model=AnalyticsOut,
    summary="Análise das tarefas",
)
def get_analytics(
    user: CurrentUser,
    service: Annotated[
        AnalyticsService,
        Depends(get_analytics_service),
    ],
    days: Annotated[int, Query(ge=1, le=90, alias="dias")] = 7,
) -> AnalyticsOut:
    return service.calculate(user.id, days)

@router.get(
    "/{task_id}",
    response_model=TaskOut,
    summary="Consultar tarefa",
)
def get_task(
    task_id: int,
    user: CurrentUser,
    service: Service,
) -> TaskOut:
    return service.search(task_id, user.id)


@router.patch(
    "/{task_id}",
    response_model=TaskOut,
    summary="Editar tarefa",
)
def update_task(
    task_id: int,
    data: TaskUpdate,
    user: CurrentUser,
    service: Service,
) -> TaskOut:
    return service.update(
        task_id,
        user.id,
        _changes(data),
    )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Excluir tarefa",
)
def delete_task(
    task_id: int,
    user: CurrentUser,
    service: Service,
) -> Response:
    service.remove(task_id, user.id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)