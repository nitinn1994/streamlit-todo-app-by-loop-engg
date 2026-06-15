from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class Task:
    title: str
    id: Optional[int] = None
    description: str = ""
    completed: bool = False
    priority: Priority = Priority.MEDIUM
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        if not self.title or not self.title.strip():
            raise ValueError("Task title cannot be empty")
        if len(self.title) > 200:
            raise ValueError("Task title must be 200 characters or fewer")
        if len(self.description) > 2000:
            raise ValueError("Task description must be 2000 characters or fewer")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": 1 if self.completed else 0,
            "priority": self.priority.value,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Task":
        id_, title, description, completed, priority, created_at = row
        return cls(
            id=id_,
            title=title,
            description=description or "",
            completed=bool(completed),
            priority=Priority(priority),
            created_at=datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S"),
        )
