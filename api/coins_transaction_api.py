from api.generic_api import GenericApi
from api.api_result import ApiResult
from models.coins_transaction import CoinTransaction
from models.page import Page


class CoinTransactionApi:
    def __init__(self, page_generic_api: GenericApi[Page]):
        self.page_generic_api = page_generic_api
        self.client = page_generic_api.client
        self.endpoint = page_generic_api.endpoint

    def add_coins(self, transaction_data: dict) -> ApiResult[None]:
        response = self.client.post(self.endpoint, data=transaction_data)
        return ApiResult(response=response, data=None)

    def get_student_transactions(self, student_id: int | str, **kwargs) -> ApiResult[Page[CoinTransaction]]:
        query_params = {
            "page": 0,
            "size": 5,
            "sortBy": "enrollmentDate",
            "sortDir": "desc"
        }
        query_params.update(kwargs)
        return self.page_generic_api.get_page(
            sub_endpoint=str(student_id),
            params=query_params,
            list_key="content",
            inner_model=CoinTransaction
        )

    def get_issued_transactions(self, **kwargs) -> ApiResult[Page[CoinTransaction]]:
        query_params = {
            "page": 0,
            "size": 5,
            "sortBy": "enrollmentDate",
            "sortDir": "desc"
        }
        query_params.update(kwargs)
        return self.page_generic_api.get_page(
            sub_endpoint="issued",
            params=query_params,
            list_key="content",
            inner_model=CoinTransaction
        )
