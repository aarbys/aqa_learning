from api.group_api import GroupApi
from models.group import Group
from tests.assertions import (
    assert_models_equal,
    assert_status,
    assert_is_not_none,
    assert_message,
    assert_error_type
    )
from dataclasses import asdict
from typing import Any
from faker import Faker

import pytest

fake = Faker('ru_RU')



def test_update_group_name(create_group, group_api: GroupApi):
    group = create_group()
    api_result = group_api.get_group_by_id(group.id)

    assert_status(api_result.response.status_code, 200)
    assert_models_equal(api_result.data, group)
    assert_is_not_none(api_result.data)

    new_name = f"Обновленная группа {fake.word().capitalize()}-{fake.random_int(min=100, max=999)}"
    group_data = prepare_group_data(
        api_group_data=api_result.data,     # type: ignore
        target_field="group_name",
        target_value=new_name
    )
    
    updated_group = group_api.update_group(group.id, group_data)
    group.group_name = new_name
    
    assert_status(updated_group.response.status_code, 200)
    assert_models_equal(updated_group.data, group,
                        ignore_fields= ('teacher', 'students'))    # type: ignore



def test_update_group_teacher(create_group, create_user, group_api: GroupApi):
    group = create_group()
    new_teacher = create_user(role="TEACHER")

    api_result = group_api.get_group_by_id(group.id)
    assert_status(api_result.response.status_code, 200)

    group_data = prepare_group_data(
        api_group_data=api_result.data,  # type: ignore
        target_field="teacher_id",
        target_value=new_teacher.id
    )

    updated_group = group_api.update_group(group.id, group_data)
    assert_status(updated_group.response.status_code, 200)
    assert_models_equal(updated_group.data.teacher, new_teacher)  # type: ignore



@pytest.mark.parametrize(
    'field, value, expected_message',
    [
        ('group_name', None, 'Название группы не может быть пустым'),
        ('group_name', ' ', 'Название группы не может быть пустым'),
        ('teacher_id', None, 'ID преподавателя обязателен'),
    ],
)
def test_update_group_with_empty_values(field, value, expected_message, create_group, group_api: GroupApi):
    group = create_group()
    api_result = group_api.get_group_by_id(group.id)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    group_data = prepare_group_data(
        api_group_data=api_result.data,  # type: ignore
        target_field=field,
        target_value=value
    )

    updated_group = group_api.update_group(group.id, group_data)

    assert_status(updated_group.response.status_code, 400)
    error = updated_group.response.json()["code"]
    msg = updated_group.response.json()["message"]

    assert_error_type(error_type=error, expected_error_type='VALIDATION_ERROR')
    assert_message(expected_message=expected_message, fact_message=msg)
























def prepare_group_data(api_group_data: Group, target_field: str, target_value: Any) -> dict:
    group_data = asdict(api_group_data)
    
    teacher = group_data.pop('teacher',None)
    group_data['teacher_id'] = teacher['id'] if teacher else None
    
    group_data.pop('id',None)
    group_data.pop('students',None)
    
    group_data[target_field] = target_value
    
    return group_data

