"""Análise de dados das tarefas com pandas - os números da página Analytics."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import pandas as pd

from app.models import Task
from app.models.enums import TaskPriority, TaskStatus
from app.repositories import TaskRepository


def js_round(value: float) -> int:
    """Arredonda como o `Math.round` do JavaScript: 12,5 vira 13."""
    return math.floor(value + 0.5)


@dataclass(frozen=True)
class Analytics:
    """Resultado da análise das tarefas de um usuário."""

    total: int
    completed: int
    completion_rate: int
    completed_in_window: int
    completed_per_day: list[dict]
    pending_per_priority: dict[TaskPriority, int]


class AnalyticsService:
    """Calcula os números da página Analytics a partir das tarefas do usuário."""

    def __init__(self, tasks: TaskRepository) -> None:
        self._tasks = tasks

    def calculate(
        self, user_id: int, days: int = 7, today: date | None = None
    ) -> Analytics:
        """Calcula as métricas do usuário, com a janela dos últimos `days` dias."""
        today = today or date.today()
        table = self._build_table(self._tasks.all_of_user(user_id))
        is_completed = table["status"] == TaskStatus.COMPLETED.value
        completed = table[is_completed]  # Somente as linhas concluídas.
        pending = table[~is_completed]  # As demais linhas são pendentes.

        total = len(table)
        per_day = self._completed_per_day(completed, days, today)
        return Analytics(
            total=total,
            completed=len(completed),
            completion_rate=(
                js_round(len(completed) / total * 100) if total else 0
            ),
            completed_in_window=sum(item["quantity"] for item in per_day),
            completed_per_day=per_day,
            pending_per_priority=self._pending_per_priority(pending),
        )

    # --- A tabela ---
    @staticmethod
    def _build_table(tasks: list[Task]) -> pd.DataFrame:
        """Monta a tabela (DataFrame) com uma linha por tarefa."""
        server_time_zone = datetime.now().astimezone().tzinfo
        table = pd.DataFrame(
            {
                "status": [task.status.value for task in tasks],
                "priority": [task.priority for task in tasks],
                "completed_at": [task.completed_at for task in tasks],
            }
        )
        table["completed_at"] = pd.to_datetime(
            table["completed_at"], utc=True
        ).dt.tz_convert(server_time_zone)
        table["completion_day"] = table["completed_at"].dt.date
        return table

    # --- As métricas ---
    @staticmethod
    def _completed_per_day(
        completed: pd.DataFrame, days: int, today: date
    ) -> list[dict]:
        """Conta as tarefas concluídas em cada dia da janela (dias sem nenhuma contam 0)."""
        window = [today - timedelta(days=n) for n in range(days - 1, -1, -1)]
        counts = completed["completion_day"].value_counts().reindex(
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
        """Conta as tarefas pendentes por prioridade, da mais urgente para a menos."""
        order = [
            priority.value
            for priority in sorted(TaskPriority, key=lambda p: p.weight)
        ]
        counts = pending["priority"].value_counts().reindex(order, fill_value=0)
        return {
            TaskPriority(priority): int(quantity)
            for priority, quantity in counts.items()
        }