from faker import Faker

fake = Faker('ru_RU')


def build_group_data(teacher_id: int, **overrides) -> dict:
    data = {
        "group_name": f"Группа {fake.word().capitalize()}-{fake.random_int(min=100, max=999)}",
        "teacher_id": teacher_id,
    }
    data.update(overrides)
    return data
