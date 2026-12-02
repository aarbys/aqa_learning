import pytest

from api.group_api import GroupApi
from tests.assertions import (
    assert_models_equal,
    assert_status,
    assert_is_none
)


def test_get_valid_group(create_group, group_api: GroupApi):
    group = create_group()
    api_result = group_api.get_group_by_id(group.id)

    assert_status(api_result.response.status_code, 200)
    assert_models_equal(api_result.data, group)


@pytest.mark.parametrize(
    "group_id, expected_status",
    [
        (-1, 404),
        (99999999, 404),
        ("invalid_id", 400),
    ]
)
def test_get_invalid_group(group_id, expected_status, group_api: GroupApi):
    api_result = group_api.get_group_by_id(group_id)

    assert_status(api_result.response.status_code, expected_status)
    assert_is_none(api_result.data)
