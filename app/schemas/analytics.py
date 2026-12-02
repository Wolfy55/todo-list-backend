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
    completion_rate: int = Field(description="Percentage of tasks completed.")
    completed_in_window: int
    completed_per_day: list[CompletedOnDay]
    pending_per_priority: dict[TaskPriority, int]
    average_completion_days: float | None = Field(
        description="Average number of days between task creation and completion; null when no tasks have been completed."
    )
    completions_by_weekday: dict[str, int] = Field(
        description="All-time task completions grouped by weekday, from monday to sunday."
    )
    on_time_percentage: int | None = Field(
        description="Percentage of completed tasks with a deadline that were completed on or before the deadline; null when no completed task has a deadline."
    )
