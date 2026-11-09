from enum import Enum

class TaskStatus(str, Enum):
    """Situação em que uma tarefa pode estar."""

    PENDING = "pending"
    COMPLETED = "completed"

class TaskPriority(str, Enum):
    """Nível de prioridade de uma tarefa, da menor para a maior."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

    @property
    def peso(self) -> int:
        """Posição na ordenação por prioridade - 0 é a mais urgente.
        Ordenar pelo texto daria "alta, baixa, media, urgente", que não é a ordem que o usuário espera ver. O peso existe para isso.
        """
        return _WEIGHTS[self]

    @classmethod
    def weights_map(cls) -> dict[str, int]:
        """Mapa `valor` -> `peso`, no formato que o `case()` do SQL consome.
        """
        return {priority.value: priority.weight for priority in cls}

_WEIGHTS = {
    TaskPriority.URGENT: 0,
    TaskPriority.HIGH: 1,
    TaskPriority.MEDIUM: 2,
    TaskPriority.LOW: 3,
}