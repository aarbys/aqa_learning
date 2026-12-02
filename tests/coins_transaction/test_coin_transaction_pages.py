import pytest

from api.coins_transaction_api import CoinTransactionApi
from tests.assertions import (
    assert_status,
    assert_is_not_none,
    assert_size,
    assert_page,
    assert_is_empty,
    assert_valid_id,
    assert_user_in_full_name,
    assert_field_equal
)

TRANSACTION_DEFAULT_PARAMS = {
    "page": 0,
    "size": 5,
    "sortBy": "enrollmentDate",
    "sortDir": "desc"
}


# GET /api/coin-transactions/issued

@pytest.mark.parametrize(
    'query_params',
    [
        {"page": 1},
        {"size": 10000},
        {"sortDir": "asc"},
        {"sortBy": "id"},
        {"sortBy": "enrollmentDate"},
    ],
)
def test_get_issued_transactions_page_list(query_params, create_coin_transaction, coin_transaction_api: CoinTransactionApi):
    create_coin_transaction()

    api_result = coin_transaction_api.get_issued_transactions(**query_params)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)

    actual_size = getattr(api_result.data, "size")
    actual_page = getattr(api_result.data, "number")

    expected_size = query_params.get("size", TRANSACTION_DEFAULT_PARAMS["size"])
    expected_page = query_params.get("page", TRANSACTION_DEFAULT_PARAMS["page"])

    assert_size(actual_size, expected_size)
    assert_page(actual_page, expected_page)


def test_get_issued_transactions_data(create_user, create_coin_transaction, coin_transaction_api: CoinTransactionApi):
    student = create_user("STUDENT")
    tx_data = create_coin_transaction(student_id=student.id, amount=75)

    api_result = coin_transaction_api.get_issued_transactions(page=0, size=5)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)
    assert_is_empty(api_result.data)

    transactions = getattr(api_result.data, "content")
    # Небольшой обходик, что у нас нет фуллнейма, а сервер вернет фулл нейм. проверим что имя и фамилия есть в student_name
    found_tx = next(
        (
            t for t in transactions
            if student.last_name in t.student_name
            and student.first_name in t.student_name
            and t.enrolled_coins == tx_data["amount"]
        ),
        None
    )

    
    assert_is_not_none(found_tx)
    assert_valid_id(found_tx.id)  # type: ignore


# --- GET /api/coin-transactions/{studentId}

def test_get_student_transactions_data(create_user, create_coin_transaction, coin_transaction_api: CoinTransactionApi):
    student = create_user("STUDENT")
    tx_data = create_coin_transaction(student_id=student.id, amount=120)

    api_result = coin_transaction_api.get_student_transactions(student.id)

    assert_status(api_result.response.status_code, 200)
    assert_is_not_none(api_result.data)
    assert_is_empty(api_result.data)

    transactions = getattr(api_result.data, "content")
    assert_size(len(transactions),1)
    assert_field_equal(transactions[0], "enrolled_coins", tx_data["amount"])
    assert_user_in_full_name(student, transactions[0].student_name)
    assert_valid_id(transactions[0].id)


@pytest.mark.parametrize(
    "student_id, expected_status",
    [
        (99999999, 404),
        (-1, 404),
        ("123", 400),
    ]
)
def test_get_invalid_student_transactions(student_id, expected_status, coin_transaction_api: CoinTransactionApi):
    api_result = coin_transaction_api.get_student_transactions(student_id)
    assert_status(api_result.response.status_code, expected_status)


@pytest.mark.parametrize(
    'query_params, status_code',
    [
        ({"page": -1}, 400),
        ({"size": -1}, 400),
        ({"sortDir": "id"}, 500),
        ({"sortBy": "invalid_field"}, 500),
    ],
)
def test_get_transactions_page_with_invalid_args(query_params, status_code, coin_transaction_api: CoinTransactionApi):
    api_result = coin_transaction_api.get_issued_transactions(**query_params)
    assert_status(api_result.response.status_code, status_code)
