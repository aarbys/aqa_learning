from api.group_api import GroupApi
from tests.assertions import (
    assert_status, 
    assert_models_equal, 
    assert_is_not_none, 
    assert_correct_id,
    assert_size
    )
import pytest

def test_add_student_to_group_positive(create_group, create_user, group_api: GroupApi):
    group = create_group()
    student = create_user("STUDENT")

    api_result = group_api.add_student_to_group(group.id, student.id)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    student_ids = [s.id for s in api_result.data.students] # type:ignore
    assert_correct_id(student_ids,student.id)

    added_student = next(s for s in api_result.data.students if s.id == student.id) # type:ignore
    assert_models_equal(added_student, student)

    get_result = group_api.get_group_by_id(group.id)
    assert_status(get_result.response.status_code, 200)
    assert_models_equal(get_result.data, api_result.data)



@pytest.mark.parametrize(
    "param",
    [
        "student",
        "group",
    ]
)
def test_add_invalid_student_or_group(param,create_user,create_group, group_api: GroupApi):
    group = create_group()
    if param == 'student':
        group = create_group()
        group_id = group.id
        student_id = 99999999
    else:
        student = create_user("STUDENT")
        student_id = student.id
        group_id = 99999999

    api_result = group_api.add_student_to_group(group_id, student_id)
    
    assert_status(api_result.response.status_code, 404)

def test_add_teacher_as_student_to_group(create_group, create_user, group_api: GroupApi):
    group = create_group()
    teacher = create_user("TEACHER")

    api_result = group_api.add_student_to_group(group.id, teacher.id)
    assert_status(api_result.response.status_code, 400)



def test_add_duplicate_student_to_group(create_group, create_user, group_api: GroupApi):
    group = create_group()
    student = create_user("STUDENT")

    first_add = group_api.add_student_to_group(group.id, student.id)
    assert_status(first_add.response.status_code, 200)

    second_add = group_api.add_student_to_group(group.id, student.id)
    assert_status(second_add.response.status_code, 400)





