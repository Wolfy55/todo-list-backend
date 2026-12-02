from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

    @property
    def weight(self) -> int:
        return {self.URGENT: 0, self.HIGH: 1, self.MEDIUM: 2, self.LOW: 3}[self]

    @property
    def peso(self) -> int:
        return self.weight

    @classmethod
    def weights_map(cls) -> dict[str, int]:
        return {item.value: item.weight for item in cls}

class OrderField(str, Enum):
    CREATED_AT = "createdAt"
    CREATED_IN = "createdIn"  # compatibilidade com clientes anteriores
    DEADLINE = "deadline"
    PRIORITY = "priority"

# Alias compatível com a nomenclatura já usada nas rotas.
orderField = OrderField

class Order(str, Enum):
    ASC = "asc"
    DESC = "desc"
