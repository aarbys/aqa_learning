from dataclasses import dataclass, field


@dataclass
class Task:
    title: str
    description: str
    rewardCoins: int
    rewardExp: int
    rewardExpSlots: int
    rewardNote: str
    dateFrom: str
    dateTo: str
    groupIds: list[int] = field(default_factory=list)

    id: int | None = None
    groupNames: list[str] | None = None
    teacherId: int | None = None
    teacherName: str | None = None
    overdue: bool | None = None
    createdAt: str | None = None


@dataclass
class TaskAnswer:
    id: int
    taskId: int
    studentId: int
    studentName: str
    attempt: int
    answerText: str
    status: str
    submittedAt: str
    teacherComment: str | None = None
    reviewedAt: str | None = None