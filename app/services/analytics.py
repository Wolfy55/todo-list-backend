from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

from app.models import Task
from app.models.enums import TaskPriority, TaskStatus
from app.repositories import TaskRepository

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def js_round(value: float) -> int:
    return math.floor(value + 0.5)


@dataclass(frozen=True)
class Analytics:
    total: int
    completed: int
    completion_rate: int
    completed_in_window: int
    completed_per_day: list[dict]
    pending_per_priority: dict[TaskPriority, int]
    average_completion_days: float | None
    completions_by_weekday: dict[str, int]
    on_time_percentage: int | None


class AnalyticsService:
    """Calcula os indicadores de produtividade e entrega das tarefas de um usuário."""

    def __init__(self, tasks: TaskRepository) -> None:
        self._tasks = tasks

    def calculate(
        self,
        user_id: int,
        days: int = 7,
        today: date | None = None,
    ) -> Analytics:
        """Monta a tabela de tarefas do usuário e calcula os indicadores de Analytics."""
        if not 1 <= days <= 90:
            raise ValueError("days must be between 1 and 90")

        today = today or date.today()
        table = self._build_table(self._tasks.all_of_user(user_id))
        completed = table[table["status"] == TaskStatus.COMPLETED.value]
        pending = table[table["status"] != TaskStatus.COMPLETED.value]
        total = len(table)
        completed_per_day = self._completed_per_day(completed, days, today)

        return Analytics(
            total=total,
            completed=len(completed),
            completion_rate=(
                js_round(len(completed) / total * 100) if total else 0
            ),
            completed_in_window=sum(
                item["quantity"] for item in completed_per_day
            ),
            completed_per_day=completed_per_day,
            pending_per_priority=self._pending_per_priority(pending),
            average_completion_days=self._average_completion_days(completed),
            completions_by_weekday=self._completions_by_weekday(completed),
            on_time_percentage=self._on_time_percentage(completed),
        )

    @staticmethod
    def _build_table(tasks: list[Task]) -> pd.DataFrame:
        """Converte as tarefas em um DataFrame, com uma linha por tarefa."""
        table = pd.DataFrame(
            {
                "status": [task.status.value for task in tasks],
                "priority": [task.priority for task in tasks],
                "deadline": [task.deadline for task in tasks],
                "created_at": [task.created_at for task in tasks],
                "completed_at": [task.completed_at for task in tasks],
            }
        )

        for column in ("created_at", "completed_at"):
            table[column] = pd.to_datetime(table[column], utc=True, errors="coerce")

        if table.empty:
            table["completion_date"] = pd.Series(dtype="object")
        else:
            table["completion_date"] = table["completed_at"].dt.date

        return table

    @staticmethod
    def _completed_per_day(
        completed: pd.DataFrame,
        days: int,
        today: date,
    ) -> list[dict]:
        """Conta as tarefas concluídas em cada um dos últimos `days` dias."""
        window = [today - timedelta(days=n) for n in range(days - 1, -1, -1)]
        counts = completed["completion_date"].value_counts().reindex(
            window, fill_value=0
        )
        return [
            {"day": day, "quantity": int(quantity)}
            for day, quantity in counts.items()
        ]

    @staticmethod
    def _pending_per_priority(
        pending: pd.DataFrame,
    ) -> dict[TaskPriority, int]:
        """Conta as tarefas pendentes por prioridade, da mais alta à mais baixa."""
        order = [
            priority.value
            for priority in sorted(TaskPriority, key=lambda item: item.weight)
        ]
        counts = pending["priority"].value_counts().reindex(order, fill_value=0)
        return {
            TaskPriority(priority): int(quantity)
            for priority, quantity in counts.items()
        }

    @staticmethod
    def _average_completion_days(completed: pd.DataFrame) -> float | None:
        """Calcula a média de dias entre a criação e a conclusão das tarefas."""
        valid = completed.dropna(subset=["created_at", "completed_at"])
        if valid.empty:
            return None

        durations = valid["completed_at"] - valid["created_at"]
        return round(float((durations.dt.total_seconds() / 86400).mean()), 1)

    @staticmethod
    def _completions_by_weekday(completed: pd.DataFrame) -> dict[str, int]:
        """Agrupa todas as tarefas concluídas pelo dia da semana."""
        completed_dates = completed["completed_at"].dropna()
        counts = (
            completed_dates.dt.dayofweek
            .value_counts()
            .reindex(range(7), fill_value=0)
        )
        return {
            WEEKDAYS[weekday]: int(quantity)
            for weekday, quantity in counts.items()
        }

    @staticmethod
    def _on_time_percentage(completed: pd.DataFrame) -> int | None:
        """Calcula o percentual concluído até o prazo entre tarefas com prazo."""
        with_deadline = completed.dropna(subset=["deadline", "completed_at"])
        if with_deadline.empty:
            return None

        completed_on_time = (
            with_deadline["completion_date"] <= with_deadline["deadline"]
        )
        return js_round(float(completed_on_time.mean()) * 100)
