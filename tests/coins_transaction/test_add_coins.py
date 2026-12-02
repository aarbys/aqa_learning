from api.coins_transaction_api import CoinTransactionApi
from api.user_api import UserApi
from tests.assertions import (
    assert_status,
    assert_error_type,
    assert_message
)
from tests.factories.coins_transaction_factory import build_coin_transaction_data

import pytest


def test_add_coins_positive(create_user, coin_transaction_api: CoinTransactionApi, user_api: UserApi):
    student = create_user("STUDENT")
    initial_coins = student.coins

    transaction_data = build_coin_transaction_data(student_id=student.id, amount=50)
    api_result = coin_transaction_api.add_coins(transaction_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=201
    )

    updated_student = user_api.get_user_by_id(student.id)
    assert_status(updated_student.response.status_code, 200)
    assert updated_student.data.coins == initial_coins + 50  # type: ignore


@pytest.mark.parametrize(
    'field, value, expected_message',
    [
        ('studentId', None, 'ID ученика обязателен'),
        ('amount', None, 'Количество коинов обязательно'),
        ('description', None, 'Описание не может быть пустым'),
        ('description', ' ', 'Описание не может быть пустым'),
    ],
)
def test_add_coins_with_empty_values(field, value, expected_message, create_user, coin_transaction_api: CoinTransactionApi):
    student = create_user("STUDENT")
    transaction_data = build_coin_transaction_data(student_id=student.id)
    transaction_data[field] = value

    api_result = coin_transaction_api.add_coins(transaction_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )
    error = api_result.response.json()["code"]
    msg = api_result.response.json()["message"]

    assert_error_type(error_type=error, expected_error_type='VALIDATION_ERROR')
    assert_message(expected_message=expected_message, fact_message=msg)


@pytest.mark.parametrize(
    'field, value, expected_status',
    [
        ('amount', 0, 400),
        ('amount', -50, 400),
        ('studentId', 99999999, 404),
        ('studentId', -1, 404),
    ],
)
def test_add_coins_with_invalid_values(field, value, expected_status, create_user, coin_transaction_api: CoinTransactionApi):
    student = create_user("STUDENT")
    transaction_data = build_coin_transaction_data(student_id=student.id)
    transaction_data[field] = value

    api_result = coin_transaction_api.add_coins(transaction_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=expected_status
    )


def test_add_coins_to_non_student(create_user, coin_transaction_api: CoinTransactionApi):
    teacher = create_user("TEACHER")
    transaction_data = build_coin_transaction_data(student_id=teacher.id)

    api_result = coin_transaction_api.add_coins(transaction_data)

    assert_status(
        status_code=api_result.response.status_code,
        expected_status_code=400
    )
