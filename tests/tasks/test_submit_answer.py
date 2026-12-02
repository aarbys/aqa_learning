import pytest
from api.task_api import TaskApi
from tests.assertions import assert_status


@pytest.mark.parametrize(
    "answer_text",
    [
        None,
        "",
        " ",
    ]
)
def test_submit_answer_with_empty_text(answer_text, create_task, task_api: TaskApi):
    task = create_task()
    api_result = task_api.submit_answer(task.id, {"answerText": answer_text})

    assert_status(api_result.response.status_code, 403)


@pytest.mark.parametrize(
    "task_id, expected_status",
    [
        (99999999, 403),
        (-1, 403),
    ]
)
def test_submit_answer_invalid_task(task_id, expected_status, task_api: TaskApi):
    api_result = task_api.submit_answer(task_id, {"answerText": "Мой ответ на задачу"})

    assert_status(api_result.response.status_code, expected_status)
