from dataclasses import dataclass


@dataclass
class CoinTransaction:
    id: int
    teacher_name: str
    student_name: str
    enrolled_coins: int
    date: str
