"""Contrato JSON de análise com os mesmos campos de AnalyticsPage."""

from datetime import date

from pydantic import Field

from app.models.enums import TaskPriority
from app.schemas.base import OutputSchema


class CompletedOnDay(OutputSchema):
    day: date
    quantity: int


class AnalyticsOut(OutputSchema):
    total: int
    completed: int
    completion_rate: int = Field(description="Percentual de tarefas concluídas.")
    completed_in_window: int = Field(
        description="Quantidade de tarefas concluídas na janela de dias."
    )
    completed_per_day: list[CompletedOnDay]
    pending_per_priority: dict[TaskPriority, int]