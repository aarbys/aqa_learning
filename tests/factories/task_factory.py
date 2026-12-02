import random
from datetime import date, timedelta
from faker import Faker

fake = Faker('ru_RU')


def build_task_data(group_ids: list[int], **overrides) -> dict:
    start_date = date.today()
    end_date = start_date + timedelta(days=random.randint(1, 14))

    data = {
        "title": fake.sentence(nb_words=3).rstrip('.'),
        "description": fake.text(max_nb_chars=100),
        "rewardCoins": random.randint(10, 100),
        "rewardExp": random.randint(50, 500),
        "rewardExpSlots": random.randint(1, 5),
        "rewardNote": fake.word(),
        "dateFrom": start_date.isoformat(),
        "dateTo": end_date.isoformat(),
        "groupIds": group_ids,
    }
    data.update(overrides)
    return data
