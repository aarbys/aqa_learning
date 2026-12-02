import pytest

from api.task_api import TaskApi
from tests.assertions import (
    assert_status,
    assert_is_none
)


def test_delete_valid_task(create_task, task_api: TaskApi):
    task = create_task()

    api_result = task_api.delete_task(task.id)
    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=200
    )

    get_result = task_api.get_task_by_id(task.id)
    assert_status(
        status_code=get_result.response.status_code,
        expected_status_code=404
    )


@pytest.mark.parametrize(
    "task_id, expected_status",
    [
        (-1, 404),
        (99999999, 404),
        ("123", 400),
    ]
)
def test_delete_invalid_task(task_id, expected_status, task_api: TaskApi):
    api_result = task_api.delete_task(task_id)

    assert_status(api_result.response.status_code, expected_status)
    assert_is_none(api_result.data)
