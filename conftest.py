import pytest
from config import AUTH_TOKEN

#api
from api.user_api import UserApi
from api.group_api import GroupApi
from api.api_client import ApiClient
from api.generic_api import GenericApi
from api.task_api import TaskApi
from api.coins_transaction_api import CoinTransactionApi

#factory
from tests.factories.user_factory import (
    build_user_data, 
    build_teacher_data,
    build_student_data
    )
from tests.factories.group_factory import build_group_data
from tests.factories.task_factory import build_task_data
from tests.factories.coins_transaction_factory import build_coin_transaction_data

#Models
from models.user import User
from models.page import Page
from models.group import Group
from models.task import Task


# Users
@pytest.fixture
def generic_api_factory(api_client: ApiClient):
    def _create_api(endpoint: str, model: type):
        return GenericApi(client=api_client, endpoint=endpoint, model=model)
    return _create_api

@pytest.fixture
def api_client() -> ApiClient:
    client = ApiClient(timeout=15)
    client.headers["Authorization"] = AUTH_TOKEN
    return client

@pytest.fixture
def user_api(generic_api_factory) -> UserApi:
    user_generic_api = generic_api_factory(endpoint="users", model=User)
    page_generic_api = generic_api_factory(endpoint="users", model=Page)
    return UserApi(
        user_generic_api=user_generic_api,
        page_generic_api=page_generic_api
                   )

@pytest.fixture
def create_user(user_api: UserApi):
    created_idx = list()
    
    def _create(role:str | None = None):
        user_data = build_user_data()
        if role is not None:
            user_data['role'] = role.upper()
        api_result = user_api.create_user(user_data)
        
        assert api_result.response.status_code == 201, (
            f"Status: {api_result.response.status_code}\n"
            f"Response: {api_result.response.text}\n"
            f"Request data: {user_data}"
        )
        assert api_result.data is not None
        assert api_result.data.id is not None
        
        
        created_idx.append(api_result.data.id)
        return api_result.data
    
    yield _create
    
    for user in created_idx:
        user_api.delete_user(user)
        

# Group
@pytest.fixture
def group_api(generic_api_factory):
    group_generic_api = generic_api_factory(endpoint="groups", model=Group)
    page_generic_api = generic_api_factory(endpoint="groups", model=Page)
    return GroupApi(group_generic_api=group_generic_api,page_generic_api=page_generic_api)



@pytest.fixture
def create_group(group_api: GroupApi, create_user):
    created_idx = list()

    def _create(teacher_id: int | None = None, **overrides):
        if teacher_id is None:
            teacher = create_user(role="TEACHER")
            teacher_id = teacher.id

        group_data = build_group_data(teacher_id=teacher_id, **overrides) # type: ignore
        api_result = group_api.create_group(group_data)

        assert api_result.response.status_code == 201, (
            f"Status: {api_result.response.status_code}\n"
            f"Response: {api_result.response.text}\n"
            f"Request data: {group_data}"
        )
        assert api_result.data is not None
        assert api_result.data.id is not None

        created_idx.append(api_result.data.id)
        return api_result.data

    yield _create

    for group_id in created_idx:
        group_api.delete_group(group_id)


# Tasks


@pytest.fixture
def task_api(generic_api_factory) -> TaskApi:
    task_generic_api = generic_api_factory(endpoint="tasks", model=Task)
    page_generic_api = generic_api_factory(endpoint="tasks", model=Page)
    return TaskApi(task_generic_api=task_generic_api, page_generic_api=page_generic_api)


@pytest.fixture
def create_task(task_api: TaskApi, create_group):
    created_idx = list()

    def _create(group_ids: list[int] | None = None, **overrides):
        if group_ids is None:
            group = create_group()
            group_ids = [group.id]

        task_data = build_task_data(group_ids=group_ids, **overrides)
        api_result = task_api.create_task(task_data)

        assert api_result.response.status_code == 201, (
            f"Status: {api_result.response.status_code}\n"
            f"Response: {api_result.response.text}"
        )
        assert api_result.data is not None and api_result.data.id is not None

        created_idx.append(api_result.data.id)
        return api_result.data

    yield _create

    for task_id in created_idx:
        task_api.delete_task(task_id)



# Coins
@pytest.fixture
def coin_transaction_api(generic_api_factory) -> CoinTransactionApi:
    page_generic_api = generic_api_factory(endpoint="coin-transactions", model=Page)
    return CoinTransactionApi(page_generic_api=page_generic_api)


@pytest.fixture
def create_coin_transaction(coin_transaction_api: CoinTransactionApi, create_user):
    def _create(student_id: int | None = None, **overrides):
        if student_id is None:
            student = create_user("STUDENT")
            student_id = student.id

        transaction_data = build_coin_transaction_data(student_id=student_id, **overrides)  # type: ignore
        api_result = coin_transaction_api.add_coins(transaction_data)

        assert api_result.response.status_code == 201, (
            f"Status: {api_result.response.status_code}\n"
            f"Response: {api_result.response.text}\n"
            f"Request data: {transaction_data}"
        )
        return transaction_data

    return _create
