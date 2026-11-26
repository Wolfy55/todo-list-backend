
from enum import Enum


class TaskStatus(str, Enum):
    """Situação em que uma tarefa pode estar."""

    PENDING = "pending"
    COMPLETED = "completed"


class TaskPriority(str, Enum):
    """Nível de prioridade de uma tarefa."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

    @property
    def peso(self) -> int:
        """Retorna o peso usado na ordenação."""
        return _WEIGHTS[self]

    @classmethod
    def weights_map(cls) -> dict[str, int]:
        """Retorna um mapa de valores e pesos."""
        return {
            priority.value: priority.peso
            for priority in cls
        }


_WEIGHTS = {
    TaskPriority.URGENT: 0,
    TaskPriority.HIGH: 1,
    TaskPriority.MEDIUM: 2,
    TaskPriority.LOW: 3,
}


class orderField(str, Enum):
    """Campos pelos quais as tarefas podem ser ordenadas."""

    CREATED_IN = "createdIn"
    DEADLINE = "deadline"
    PRIORITY = "priority"


class Order(str, Enum):
    """Sentido da ordenação."""

    ASC = "asc"
    DESC = "desc"
