from dataclasses import asdict
from datetime import date, timedelta
from typing import Any
import random
from faker import Faker
import pytest

from api.task_api import TaskApi
from models.task import Task
from tests.assertions import (
    assert_models_equal,
    assert_status,
    assert_is_not_none,
    assert_message,
    assert_error_type,
    assert_correct_id,
    assert_field_equal
)

fake = Faker('ru_RU')


def prepare_task_data(api_task_data: Task, target_field: str, target_value: Any) -> dict:
    task_data = asdict(api_task_data)

    for readonly_field in ('id', 'groupNames', 'teacherId', 'teacherName', 'overdue', 'createdAt'):
        task_data.pop(readonly_field, None)

    task_data[target_field] = target_value
    return task_data


@pytest.mark.parametrize(
    'changed_field, new_value_factory',
    [
        ('title', lambda: fake.sentence(nb_words=3).rstrip('.')),
        ('description', lambda: fake.text(max_nb_chars=120)),
        ('rewardCoins', lambda: random.randint(10, 500)),
        ('rewardExp', lambda: random.randint(50, 1000)),
        ('rewardExpSlots', lambda: random.randint(1, 10)),
        ('rewardNote', lambda: fake.word()),
        ('dateFrom', lambda: date.today().isoformat()),
        ('dateTo', lambda: (date.today() + timedelta(days=7)).isoformat()),
    ],
)
def test_update_task_data(changed_field, new_value_factory, create_task, task_api: TaskApi):
    task = create_task()
    api_result = task_api.get_task_by_id(task.id)

    assert_status(api_result.response.status_code, 200)
    assert_models_equal(api_result.data, task, timestamp_fields=["createdAt"])
    assert_is_not_none(api_result.data)

    new_value = new_value_factory()
    task_data = prepare_task_data(
        api_task_data=api_result.data,  # type: ignore
        target_field=changed_field,
        target_value=new_value
    )

    updated_task = task_api.update_task(task.id, task_data)
    assert_status(updated_task.response.status_code, 200)
    assert_field_equal(updated_task.data, changed_field, new_value)


def test_update_task_groups(create_task, create_group, task_api: TaskApi):
    task = create_task()
    new_group = create_group()

    api_result = task_api.get_task_by_id(task.id)
    assert_status(api_result.response.status_code, 200)

    task_data = prepare_task_data(
        api_task_data=api_result.data,  # type: ignore
        target_field="groupIds",
        target_value=[new_group.id]
    )

    updated_task = task_api.update_task(task.id, task_data)
    assert_status(updated_task.response.status_code, 200)
    assert_correct_id(updated_task.data.groupIds, new_group.id)  # type: ignore


@pytest.mark.parametrize(
    'field, value, expected_message',
    [
        ('title', None, 'Название задачи не может быть пустым'),
        ('title', ' ', 'Название задачи не может быть пустым'),
        ('dateFrom', None, 'Дата начала обязательна'),
        ('dateFrom', ' ', 'Дата начала обязательна'),
        ('dateTo', None, 'Дата окончания обязательна'),
        ('dateTo', ' ', 'Дата окончания обязательна'),
        ('groupIds', [], 'Список групп не может быть пустым'),
        ('groupIds', None, 'Список групп не может быть пустым'),
    ],
)
def test_update_task_with_empty_values(field, value, expected_message, create_task, task_api: TaskApi):
    task = create_task()
    api_result = task_api.get_task_by_id(task.id)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    task_data = prepare_task_data(
        api_task_data=api_result.data,  # type: ignore
        target_field=field,
        target_value=value
    )

    updated_task = task_api.update_task(task.id, task_data)

    assert_status(updated_task.response.status_code, 400)
    error = updated_task.response.json()["code"]
    msg = updated_task.response.json()["message"]

    assert_error_type(error_type=error, expected_error_type='VALIDATION_ERROR')
    assert_message(expected_message=expected_message, fact_message=msg)
