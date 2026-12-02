import pytest
from api.group_api import GroupApi
from tests.assertions import (
    assert_models_equal,
    assert_status,
    assert_is_not_none,
    assert_size,
    assert_page,
    assert_is_empty,
    assert_valid_id
)

GROUP_DEFAULT_PARAMS = {
    "page": 0,
    "size": 5,
    "sortBy": "id",
    "sortDir": "asc"
}


@pytest.mark.parametrize(
    'query_params',
    [
        {"page": 1},
        {"size": 10000},
        {"sortDir": "desc"},
        {"sortBy": "id"},
        {"sortBy": "name"},
    ],
)
def test_get_group_page_list(query_params, create_group, group_api: GroupApi):
    create_group()

    api_result = group_api.get_my_groups(**query_params)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    actual_size = getattr(api_result.data, "size")
    actual_page = getattr(api_result.data, "number")

    expected_size = query_params.get("size", GROUP_DEFAULT_PARAMS["size"])
    expected_page = query_params.get("page", GROUP_DEFAULT_PARAMS["page"])

    assert_size(actual_size, expected_size)
    assert_page(actual_page, expected_page)


def test_get_group_page_data(create_group, group_api: GroupApi):
    group = create_group()

    query_params = {
        "page": 0,
        "size": 1,
        "sortBy": "id",
        "sortDir": "desc"
    }

    api_result = group_api.get_my_groups(**query_params)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    page_data = api_result.data
    assert_is_empty(page_data)

    groups_list = getattr(page_data, "content")
    structure_dto = next((g for g in groups_list if getattr(g, "id") == group.id), None)
    assert_is_not_none(structure_dto)

    assert_valid_id(structure_dto.id)  # type: ignore
    assert_models_equal(structure_dto, group)  # type: ignore


@pytest.mark.parametrize(
    'query_params, status_code',
    [
        ({"page": -1}, 400),
        ({"size": -1}, 400),
        ({"sortDir": "id"}, 500),
        ({"sortBy": "sasdasddsa"}, 500),
    ],
)
def test_get_group_page_with_invalid_args(query_params, status_code, group_api: GroupApi):
    query_params_data = {
        "page": 0,
        "size": 1,
        "sortBy": "id",
        "sortDir": "desc"
    }
    query_params_data.update(**query_params)
    api_result = group_api.get_my_groups(**query_params_data)
    assert_status(api_result.response.status_code, status_code)


def test_get_group_page_with_invalid_query(group_api: GroupApi):
    query_params = {"invalid_data": "str"}

    api_result = group_api.get_my_groups(**query_params)
    print(query_params)
    assert_status(api_result.response.status_code, 500)
