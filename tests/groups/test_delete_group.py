import pytest

from api.group_api import GroupApi
from tests.assertions import (
    assert_status,
    assert_is_none
)


def test_delete_valid_group(create_group, group_api: GroupApi):
    group = create_group()

    api_result = group_api.delete_group(group.id)
    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=200
    )

    get_result = group_api.get_group_by_id(group.id)
    assert_status(
        status_code=get_result.response.status_code,
        expected_status_code=404
    )


@pytest.mark.parametrize(
    "group_id",
    [
        -1,
        99999999,
        "123",
    ]
)
def test_delete_invalid_group(group_id, group_api: GroupApi):
    api_result = group_api.delete_group(group_id)

    assert_status(api_result.response.status_code, 400)
    assert_is_none(api_result.data)
