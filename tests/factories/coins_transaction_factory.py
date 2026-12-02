import random
from faker import Faker

fake = Faker('ru_RU')


def build_coin_transaction_data(student_id: int, **overrides) -> dict:
    data = {
        "studentId": student_id,
        "amount": random.randint(10, 100),
        "description": fake.sentence(nb_words=4).rstrip('.'),
    }
    data.update(overrides)
    return data
