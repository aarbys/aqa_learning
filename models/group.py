from dataclasses import dataclass, field
from models.user import User


@dataclass
class Group:
    group_name: str
    id: int | None = None
    teacher: User | None = None
    students: list[User] = field(default_factory=list)
