from api.group_api import GroupApi
from tests.assertions import (
    assert_status, 
    assert_models_equal, 
    assert_is_not_none, 
    assert_correct_id,
    assert_size
    )
import pytest

def test_remove_student_from_group_positive(create_group, create_user, group_api: GroupApi):
    group = create_group()
    student = create_user("STUDENT")

    add_result = group_api.add_student_to_group(group.id, student.id)
    assert_status(add_result.response.status_code, 200)

    remove_result = group_api.remove_student_from_group(group.id, student.id)
    assert_status(remove_result.response.status_code, 200)
    assert_is_not_none(remove_result.data)
    assert_size(len(remove_result.data.students), 0) # type: ignore
    
    get_result = group_api.get_group_by_id(group.id)
    assert_status(get_result.response.status_code, 200)
    assert_models_equal(get_result.data, remove_result.data)


@pytest.mark.parametrize(
    "param",
    [
        "student",
        "group",
    ]
)
def test_remove_nonexistent_student_or_group(param, create_user, create_group, group_api: GroupApi):
    if param == "student":
        group = create_group()
        group_id = group.id
        student_id = 99999999
    else:
        student = create_user("STUDENT")
        student_id = student.id
        group_id = 99999999

    api_result = group_api.remove_student_from_group(group_id, student_id)
    assert_status(api_result.response.status_code, 404)


def test_remove_student_not_in_group(create_group, create_user, group_api: GroupApi):
    group = create_group()
    student = create_user("STUDENT")

    api_result = group_api.remove_student_from_group(group.id, student.id)
    assert_status(api_result.response.status_code, 400)


def test_remove_teacher_as_student_from_group(create_group, create_user, group_api: GroupApi):
    group = create_group()
    other_teacher = create_user("TEACHER")

    res_own_teacher = group_api.remove_student_from_group(group.id, group.teacher.id)  # type: ignore
    assert_status(res_own_teacher.response.status_code, 400)

    res_other_teacher = group_api.remove_student_from_group(group.id, other_teacher.id)
    assert_status(res_other_teacher.response.status_code, 400)


def test_remove_student_twice(create_group, create_user, group_api: GroupApi):
    group = create_group()
    student = create_user("STUDENT")

    add_result = group_api.add_student_to_group(group.id, student.id)
    assert_status(add_result.response.status_code, 200)

    first_remove = group_api.remove_student_from_group(group.id, student.id)
    assert_status(first_remove.response.status_code, 200)

    second_remove = group_api.remove_student_from_group(group.id, student.id)
    assert_status(second_remove.response.status_code, 400)
