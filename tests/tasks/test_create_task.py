from datetime import date, timedelta
import pytest

from api.task_api import TaskApi
from models.task import Task
from tests.assertions import (
    assert_models_equal,
    assert_valid_id,
    assert_status,
    assert_error_type,
    assert_message
)
from tests.factories.task_factory import build_task_data


def test_create_task_positive(create_group, task_api: TaskApi):
    group = create_group()
    task_data = build_task_data(group_ids=[group.id])

    api_result = task_api.create_task(task_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=201
    )

    expected_task = Task(**task_data)
    assert_models_equal(
        model=api_result.data,
        expected_model=expected_task,
        ignore_fields={
            "id",
            "groupNames",
            "teacherId",
            "teacherName",
            "overdue",
            "createdAt"
        }
    )
    assert_valid_id(api_result.data.id)  # type: ignore


@pytest.mark.parametrize(
    'field, value, expected_message',
    [
        ('title', None, 'Название задачи не может быть пустым'),
        ('title', ' ', 'Название задачи не может быть пустым'),
        ('dateFrom', None, 'Дата начала обязательна'),
        ('dateTo', None, 'Дата окончания обязательна'),
        ('groupIds', [], 'Список групп не может быть пустым'),
        ('groupIds', None, 'Список групп не может быть пустым'),
    ],
)
def test_create_task_with_empty_values(field, value, expected_message, create_group, task_api: TaskApi):
    group = create_group()
    task_data = build_task_data(group_ids=[group.id])
    task_data[field] = value

    api_result = task_api.create_task(task_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )
    error = api_result.response.json()["code"]
    msg = api_result.response.json()["message"]

    assert_error_type(error_type=error, expected_error_type='VALIDATION_ERROR')
    assert_message(expected_message=expected_message, fact_message=msg)


@pytest.mark.parametrize(
    'field, value, expected_status',
    [
        ('rewardCoins', -10, 400),
        ('rewardExp', -50, 400),
        ('rewardExpSlots', -1, 400),
        ('dateFrom', '2026-02-29', 400),
        ('dateTo', 'invalid-date', 400),
        ('dateTo', (date.today() - timedelta(days=2)).isoformat(), 400),
        ('groupIds', [99999999], 400),
        ('groupIds', [-1], 400),
    ],
)
def test_create_task_with_invalid_values(field, value, expected_status, create_group, task_api: TaskApi):
    group = create_group()
    task_data = build_task_data(group_ids=[group.id])
    task_data[field] = value

    api_result = task_api.create_task(task_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=expected_status
    )
