from api.generic_api import GenericApi

from models.group import Group

from models.page import Page
from api.api_result import ApiResult
from models.model_parser import ModelParser

class GroupApi:
    def __init__(self, group_generic_api: GenericApi, page_generic_api: GenericApi):
        self.group_generic_api = group_generic_api
        self.page_generic_api = page_generic_api

    def get_group_by_id(self, group_id: int) -> ApiResult[Group]:
        return self.group_generic_api.get_by_id(group_id)

    def get_all_groups(self) -> ApiResult[list[Group]]:
        return self.group_generic_api.get_all()

    def create_group(self, group_id: dict) -> ApiResult[Group]:
        return self.group_generic_api.create(group_id)

    def update_group(self, group_id: int | str, group_data: dict) -> ApiResult[Group]:
        return self.group_generic_api.update(item_id=group_id, 
                                       data=group_data)
    def delete_group(self, group_id: int | str) -> ApiResult[Group]:
        return self.group_generic_api.delete(item_id=group_id)
    
    
    def get_my_groups(self,**kwargs) -> ApiResult[Page[Group]]:
        query_params = {
            "page": 0,
            "size": 5,
            "sortBy": 'id',
            "sortDir":'asc'
        }
        query_params.update(kwargs)
        return self.page_generic_api.get_page(
            sub_endpoint=None,
            params=query_params,
            list_key="content",
            inner_model=Group
            )
        
    def add_student_to_group(self, group_id: int | str, student_id: int | str) -> ApiResult[Group]:
        response = self.group_generic_api.client.post(
            self.group_generic_api.endpoint,
            group_id,
            "students",
            student_id
        )
        model = None
        if 200 <= response.status_code < 300 and response.content:
            model = ModelParser.parse(response.json(), Group)
        return ApiResult(response=response, data=model)
    
    def remove_student_from_group(self, group_id: int | str, student_id: int | str) -> ApiResult[Group]:
        response = self.group_generic_api.client.delete(
            self.group_generic_api.endpoint,
            group_id,
            "students",
            student_id
        )
        model = None
        if 200 <= response.status_code < 300 and response.content:
            model = ModelParser.parse(response.json(), Group)
        return ApiResult(response=response, data=model)
