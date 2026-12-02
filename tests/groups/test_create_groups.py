import pytest
from api.group_api import GroupApi
from models.group import Group
from tests.assertions import (
    assert_models_equal,
    assert_valid_id,
    assert_status,
    assert_error_type,
    assert_message
)
from tests.factories.group_factory import build_group_data


def test_create_group_positive(create_user, group_api: GroupApi):
    teacher = create_user(role="TEACHER")
    group_data = build_group_data(teacher_id=teacher.id)

    api_result = group_api.create_group(group_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=201
    )

    expected_group = Group(
        group_name=group_data["group_name"],
        teacher=teacher,
        students=[]
    )

    assert_models_equal(
        model=api_result.data,
        expected_model=expected_group,
        ignore_fields={"id"}
    )
    assert_valid_id(api_result.data.id) # type: ignore


@pytest.mark.parametrize(
    'field, value, expected_message',
    [
        ('group_name', None, 'Название группы не может быть пустым'),
        ('group_name', ' ', 'Название группы не может быть пустым'),
        ('teacher_id', None, 'ID преподавателя обязателен'),
    ],
)
def test_create_group_with_empty_values(field, value, expected_message, create_user, group_api: GroupApi):
    teacher = create_user(role="TEACHER")
    group_data = build_group_data(teacher_id=teacher.id)
    group_data[field] = value

    api_result = group_api.create_group(group_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )
    error = api_result.response.json()["code"]
    msg = api_result.response.json()["message"]

    assert_error_type(error_type=error, expected_error_type='VALIDATION_ERROR')
    assert_message(expected_message=expected_message, fact_message=msg)


@pytest.mark.parametrize(
    'invalid_teacher_id, expected_status',
    [
        (99999999, 404),
        (-1, 400), 
    ],
)
def test_create_group_with_invalid_teacher_id(invalid_teacher_id, expected_status, group_api: GroupApi):
    group_data = build_group_data(teacher_id=invalid_teacher_id)

    api_result = group_api.create_group(group_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=expected_status
    )


def test_create_group_with_student_instead_of_teacher(create_user, group_api: GroupApi):
    student = create_user(role="STUDENT")
    group_data = build_group_data(teacher_id=student.id)

    api_result = group_api.create_group(group_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )


def test_create_group_duplicate_name(create_user, group_api: GroupApi):
    teacher = create_user(role="TEACHER")
    group_data_1 = build_group_data(teacher_id=teacher.id)

    base_group = group_api.create_group(group_data_1)
    assert_status(
        status_code=base_group.response.status_code,
        expected_status_code=201
    )

    group_data_2 = build_group_data(teacher_id=teacher.id)
    group_data_2["group_name"] = group_data_1["group_name"]

    api_result = group_api.create_group(group_data_2)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )
